// The viewer's server in Go: the React viewer of web/ and its API on Fiber, the model run by ONNX Runtime
// (docs/adr/0094). No Python and no PyTorch where it runs: the built viewer (web/dist), an ONNX file and the
// runtime's shared library.
//
//	cd goserve && go run ./cmd/viewer_server      then http://localhost:9004
//
// What differs between machines (the environment, else paths.json of the repository):
//
//	FP_ORT_LIB      ONNX Runtime's shared library (onnxruntime.dll, libonnxruntime.so), the version
//	                the binding in go.mod is built for: 1.31.0
//	FP_ONNX         the model, default exported/r50v2_1024.onnx (python tools/inference/export_onnx.py
//	                weights/r50v2_1024.pt exported/r50v2_1024.onnx)
//
// and from the environment alone:
//
//	FP_ORT_THREADS  the runtime's threads, default its own choice (every core)
//	FP_HOST         default localhost (127.0.0.1 and ::1); 0.0.0.0 in a container
//
// The layers:
//
//	cmd/viewer_server   the start: the settings, the model, the sockets
//	handlers/h_*        the routes: a request taken apart, a service called, its answer given back
//	services/svc_*      what is reckoned: the picture to the model's input, the masks to polygons, the COCO answer,
//	                    the gallery's names, which kept answer serves; held to Python by the golden runs
//	engine              the model: the ONNX file and ONNX Runtime
//	store               the disk: the gallery's files, the kept answers
//	config              the constants and the folders
package main

import (
	"fmt"
	"log"
	"net"
	"os"
	"path/filepath"
	"strconv"
	"sync"

	"github.com/gofiber/fiber/v3"
	"github.com/gofiber/fiber/v3/middleware/static"

	"github.com/panedrone/torch-floorplans/goserve/config"
	"github.com/panedrone/torch-floorplans/goserve/engine"
	"github.com/panedrone/torch-floorplans/goserve/handlers"
)

func main() {
	if err := config.Init(); err != nil {
		log.Fatal(err)
	}
	lib, ok := config.Value("FP_ORT_LIB")
	if !ok {
		log.Fatal("FP_ORT_LIB is not set: the path of ONNX Runtime's shared library, in the environment or in paths.json")
	}
	model, ok := config.Value("FP_ONNX")
	if !ok {
		model = filepath.Join(config.Root(), filepath.FromSlash(config.Model))
	}
	threads := 0
	if v := os.Getenv("FP_ORT_THREADS"); v != "" {
		n, err := strconv.Atoi(v)
		if err != nil {
			log.Fatalf("FP_ORT_THREADS: %v", err)
		}
		threads = n
	}
	if err := engine.Load(lib, model, threads); err != nil {
		log.Fatal(err)
	}
	m := engine.Info()

	app := fiber.New(fiber.Config{
		AppName:      "floor plans viewer",
		BodyLimit:    config.MaxBytes + 1024*1024,
		ErrorHandler: handlers.OnError,
	})
	handlers.AddWebAPI(app, config.Gallery())
	app.Use("/", static.New(config.WebDist())) // last: it takes every path the routes above leave

	host := os.Getenv("FP_HOST")
	if host == "" {
		host = "localhost"
	}
	// localhost is 127.0.0.1 and ::1 whatever the hosts file says: a client may try ::1 first
	hosts := []string{host}
	if host == "localhost" {
		hosts = []string{"127.0.0.1", "::1"}
	}
	var lns []net.Listener
	for _, h := range hosts {
		ln, err := net.Listen("tcp", net.JoinHostPort(h, strconv.Itoa(config.Port)))
		if err != nil {
			log.Printf("not listening on %s:%d: %v", h, config.Port, err)
			continue
		}
		lns = append(lns, ln)
	}
	if len(lns) == 0 {
		log.Fatalf("cannot listen on %s:%d", host, config.Port)
	}
	fmt.Printf("%s: %s epoch %d, input %d, ONNX Runtime on the CPU\nthe viewer: http://%s:%d\n",
		config.Rel(model), m.Checkpoint, m.Epoch, m.Size, host, config.Port)
	// one listener of the sockets, so Fiber's banner is printed once
	log.Fatal(app.Listener(together(lns)))
}

// sockets is several listeners served as one: a connection of any of them is the next one accepted.
type sockets struct {
	lns   []net.Listener
	conns chan net.Conn
	errs  chan error
	done  chan struct{}
	once  sync.Once
}

func together(lns []net.Listener) net.Listener {
	if len(lns) == 1 {
		return lns[0]
	}
	s := &sockets{lns: lns, conns: make(chan net.Conn), errs: make(chan error, len(lns)), done: make(chan struct{})}
	for _, ln := range lns {
		go func() {
			for {
				c, err := ln.Accept()
				if err != nil {
					s.errs <- err
					return
				}
				select {
				case s.conns <- c:
				case <-s.done:
					c.Close()
					return
				}
			}
		}()
	}
	return s
}

func (s *sockets) Accept() (net.Conn, error) {
	select {
	case c := <-s.conns:
		return c, nil
	case err := <-s.errs:
		return nil, err
	case <-s.done:
		return nil, net.ErrClosed
	}
}

func (s *sockets) Close() error {
	var first error
	s.once.Do(func() {
		close(s.done)
		for _, ln := range s.lns {
			if err := ln.Close(); err != nil && first == nil {
				first = err
			}
		}
	})
	return first
}

func (s *sockets) Addr() net.Addr { return s.lns[0].Addr() }
