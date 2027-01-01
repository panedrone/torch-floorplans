package services

import (
	"crypto/sha1"
	"encoding/hex"
	"fmt"
	"image"
	"io"
	"net/http"
	"path"
	"path/filepath"
	"strings"
	"time"

	"github.com/panedrone/torch-floorplans/goserve/config"
	"github.com/panedrone/torch-floorplans/goserve/engine"
	"github.com/panedrone/torch-floorplans/goserve/store"
)

// the disk and the net, replaced in the tests
var (
	modelPath      = engine.Path
	runtimeVersion = engine.RuntimeVersion
	readFile       = store.Read
	fileStamp      = store.Stamp
	readKept       = store.ReadJSON
	writeKept      = store.WriteJSON
	httpGet        = fetch
)

// Predict is the answer for one picture.
func Predict(pic *image.RGBA, name string) (Coco, error) {
	objects, err := Detect(pic)
	if err != nil {
		return Coco{}, err
	}
	b := pic.Bounds()
	return NewCoco(name, b.Dy(), b.Dx(), objects, config.Rel(modelPath()), config.Device, modelInfo().CocoCats), nil
}

// cacheKey names the kept answer of a gallery image: another model, threshold or list of classes given out, or a
// changed image, is another file, so nothing has to be thrown away; a stale file is just never read again. whose
// is the model's stamp, or "latest" for the last answer of an image whatever model made it.
func cacheKey(whose, imageStamp string) string {
	m := modelInfo()
	shapes := strings.Join(m.PolyClasses, ",") + "-" + strings.Join(m.OffClasses, ",")
	sum := sha1.Sum([]byte(fmt.Sprintf("%s|%s|%v|%s|%s", whose, config.Device, m.MinConf, imageStamp, shapes)))
	return hex.EncodeToString(sum[:]) + ".json"
}

// OfGallery is the answer for a gallery image: the one kept on disk -- this model's own, else the last one of any
// model (its badge in the viewer names the model that made it), so that a new model does not predict the whole
// gallery again unasked -- or predicted and kept. refresh (the viewer's "predict again") always predicts.
func OfGallery(file, name string, refresh bool) (Coco, error) {
	imageStamp, err := fileStamp(file)
	if err != nil {
		return Coco{}, err
	}
	modelStamp, err := fileStamp(modelPath())
	if err != nil {
		return Coco{}, err
	}
	own := filepath.Join(config.PredCache(), cacheKey(modelStamp, imageStamp))
	latest := filepath.Join(config.PredCache(), cacheKey("latest", imageStamp))
	var out Coco
	if !refresh && (readKept(own, &out) || readKept(latest, &out)) {
		return out, nil
	}
	data, err := readFile(file)
	if err != nil {
		return Coco{}, err
	}
	pic, err := Decode(data)
	if err != nil {
		return Coco{}, &BadRequest{name + ": not an image"}
	}
	if out, err = Predict(pic, name); err != nil {
		return Coco{}, err
	}
	if err := writeKept(own, out); err != nil {
		return Coco{}, err
	}
	return out, writeKept(latest, out)
}

// OfBytes is the answer for an uploaded or downloaded picture; save puts it into the gallery first, and it is then
// answered as a gallery image.
func OfBytes(dirs []string, data []byte, name string, save bool) (Coco, error) {
	pic, err := Decode(data)
	if err != nil {
		return Coco{}, &BadRequest{name + ": not an image"}
	}
	if !save {
		return Predict(pic, name)
	}
	saved, err := SaveToGallery(dirs, data, pic, name)
	if err != nil {
		return Coco{}, err
	}
	file, err := PathOf(dirs, saved)
	if err != nil {
		return Coco{}, err
	}
	return OfGallery(file, saved, false)
}

func fetch(url string) ([]byte, error) {
	req, err := http.NewRequest(http.MethodGet, url, nil)
	if err != nil {
		return nil, err
	}
	req.Header.Set("User-Agent", "torch-floorplans")
	resp, err := (&http.Client{Timeout: 30 * time.Second}).Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode >= 400 {
		return nil, fmt.Errorf("HTTP %s", resp.Status)
	}
	return io.ReadAll(io.LimitReader(resp.Body, config.MaxBytes))
}

// Download gives the bytes behind a URL and a name for them: the last part of its path.
func Download(url string) ([]byte, string, error) {
	if !strings.HasPrefix(url, "http://") && !strings.HasPrefix(url, "https://") {
		return nil, "", &BadRequest{"http(s) URL expected"}
	}
	data, err := httpGet(url)
	if err != nil {
		return nil, "", &BadRequest{fmt.Sprintf("%s: %v", url, err)}
	}
	name := path.Base(strings.SplitN(url, "?", 2)[0])
	if name == "" || name == "." || name == "/" {
		name = "url"
	}
	return data, name, nil
}

// Stages is the training's schedule as the model's file has it, for the viewer's status bar.
func Stages() []engine.Stage { return modelInfo().Stages }

// Who is the build that answers and what runs it, as the Python server tells it (backend/engine.py whoiam).
type Who struct {
	Version        *string `json:"version"` // null: the model's file does not say
	Epoch          int     `json:"epoch"`
	Runtime        string  `json:"runtime"`
	RuntimeVersion string  `json:"runtime_version"`
	Device         string  `json:"device"`
	Model          string  `json:"model"`
	Icon           string  `json:"icon"` // the runtime's logo (web/public), from the page's root
}

// WhoIAm is for the viewer's header.
func WhoIAm() Who {
	m := modelInfo()
	w := Who{Epoch: m.Epoch, Runtime: "ONNX", RuntimeVersion: runtimeVersion(), Device: config.Device,
		Model: config.Rel(modelPath()), Icon: "logos/onnx.svg"}
	if m.Version != "" {
		w.Version = &m.Version
	}
	return w
}
