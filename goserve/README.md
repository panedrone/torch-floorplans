# goserve

The viewer's server in Go: the React viewer of
`web/` and its API on Fiber, the model run by ONNX Runtime. Where it runs there is no Python, no PyTorch and no
OpenCV: the executable, the runtime's shared library, an ONNX file and `web/dist`.

```
python tools/inference/export_onnx.py weights/r50v2_1024.pt exported/r50v2_1024.onnx
cd goserve
go run ./cmd/viewer_server        # http://localhost:9004
```

It needs Go with a C compiler (the runtime's binding is cgo) and ONNX Runtime 1.31.0, the version the
binding in `go.mod` is built for (another one is refused at the start). `FP_ORT_LIB` names the
runtime's shared library and `FP_ONNX` another model, in the environment or in `paths.json` of the repository;
`FP_ORT_THREADS` and `FP_HOST` come from the environment alone. The start of `cmd/viewer_server/main.go` lists
them and the layers.

- `handlers/h_*` — the routes: a request taken apart, a service called, its answer given back.
- `services/svc_*` — everything that is reckoned: the picture to the model's input, the masks to polygons, the COCO
  answer, the gallery's names, which kept answer serves.
- `engine` — the model: the ONNX file and the runtime. The file tells its classes and the rules of what is given
  out in its metadata; nothing of that is written here.
- `store` — the disk: the gallery's files and the kept answers. `config` — the constants and the folders.

What OpenCV and torchvision do in the Python server is ported in `services`, and held to them by golden runs:

```
python tools/inference/go_golden.py     # the kept numbers anew: goserve/services/testdata/golden.json
cd goserve && go test ./...
```
