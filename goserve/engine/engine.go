// Package engine is the one model of the server: an ONNX file (tools/inference/export_onnx.py) run by ONNX Runtime.
// The file tells what it is in its metadata; nothing about a model is written here twice.
package engine

import (
	"encoding/json"
	"errors"
	"fmt"
	"sync"

	ort "github.com/yalue/onnxruntime_go"
)

// Meta is what the export wrote into the file under the key "floorplans".
type Meta struct {
	Checkpoint    string     `json:"checkpoint"`
	Version       string     `json:"version"` // the build, "v238"; empty: the file does not say
	Epoch         int        `json:"epoch"`
	Size          int        `json:"size"`     // the input side
	MinConf       float64    `json:"min_conf"` // the model's own threshold: nothing under it comes out
	Pad           bool       `json:"pad"`      // the black square of docs/adr/0014: a small sheet is not stretched
	Neg           bool       `json:"neg"`      // trained on the negative (docs/adr/0065)
	Colour        bool       `json:"colour"`
	Classes       []string   `json:"classes"` // the model's labels 1..n
	CocoCats      []string   `json:"coco_cats"`
	PolyClasses   []string   `json:"poly_classes"`
	OffClasses    []string   `json:"off_classes"`
	RegionClasses []string   `json:"region_classes"`
	RegionPart    float64    `json:"region_part"`
	PolyTol       [3]float64 `json:"poly_tol"`
	Stages        []Stage    `json:"stages"`
}

// Stage is a row of the training's schedule, for the viewer's status bar.
type Stage struct {
	First int     `json:"first"`
	Last  int     `json:"last"`
	Stage string  `json:"stage"`
	LR    float64 `json:"lr"`
}

// Raw is the model's answer for one picture: N boxes (x0, y0, x1, y1), labels from 1, scores, and a mask of
// Side x Side probabilities for every box.
type Raw struct {
	N, Side int
	Boxes   []float32
	Labels  []int64
	Scores  []float32
	Masks   []float32
}

var (
	lock    sync.Mutex // one picture on the network at a time
	session *ort.DynamicAdvancedSession
	meta    Meta
	path    string
)

// Load starts ONNX Runtime from its shared library and opens the model; threads 0 leaves their number to the
// runtime.
func Load(lib, model string, threads int) error {
	ort.SetSharedLibraryPath(lib)
	if err := ort.InitializeEnvironment(); err != nil {
		return fmt.Errorf("%s: %w", lib, err)
	}
	opts, err := ort.NewSessionOptions()
	if err != nil {
		return err
	}
	defer opts.Destroy()
	if threads > 0 {
		if err := opts.SetIntraOpNumThreads(threads); err != nil {
			return err
		}
	}
	s, err := ort.NewDynamicAdvancedSession(model, []string{"image"}, []string{"boxes", "labels", "scores", "masks"}, opts)
	if err != nil {
		return fmt.Errorf("%s: %w", model, err)
	}
	md, err := s.GetModelMetadata()
	if err != nil {
		return fmt.Errorf("%s: %w", model, err)
	}
	defer md.Destroy()
	text, found, err := md.LookupCustomMetadataMap("floorplans")
	if err != nil {
		return fmt.Errorf("%s: %w", model, err)
	}
	if !found {
		return fmt.Errorf("%s: no \"floorplans\" in its metadata: export it again with tools/inference/export_onnx.py", model)
	}
	var m Meta
	if err := json.Unmarshal([]byte(text), &m); err != nil {
		return fmt.Errorf("%s: its metadata: %w", model, err)
	}
	if !m.Pad || m.Colour {
		return fmt.Errorf("%s: only a grey model with the black square (docs/adr/0014) is served", model)
	}
	session, meta, path = s, m, model
	return nil
}

// Info is what the loaded model tells about itself.
func Info() Meta { return meta }

// RuntimeVersion is the version of the loaded ONNX Runtime.
func RuntimeVersion() string { return ort.GetVersion() }

// Path is the file of the loaded model.
func Path() string { return path }

// Run gives the model a picture as 3 x h x w numbers of 0..1.
func Run(x []float32, h, w int) (Raw, error) {
	lock.Lock()
	defer lock.Unlock()
	in, err := ort.NewTensor(ort.NewShape(3, int64(h), int64(w)), x)
	if err != nil {
		return Raw{}, err
	}
	defer in.Destroy()
	outs := []ort.Value{nil, nil, nil, nil}
	if err := session.Run([]ort.Value{in}, outs); err != nil {
		return Raw{}, err
	}
	for _, o := range outs {
		defer o.Destroy()
	}
	boxes, ok1 := outs[0].(*ort.Tensor[float32])
	labels, ok2 := outs[1].(*ort.Tensor[int64])
	scores, ok3 := outs[2].(*ort.Tensor[float32])
	masks, ok4 := outs[3].(*ort.Tensor[float32])
	if !ok1 || !ok2 || !ok3 || !ok4 {
		return Raw{}, errors.New("the model's outputs are not boxes, labels, scores and masks")
	}
	raw := Raw{N: len(scores.GetData())}
	if shape := masks.GetShape(); len(shape) == 4 {
		raw.Side = int(shape[3])
	}
	raw.Boxes = append(raw.Boxes, boxes.GetData()...) // copies: the runtime's memory goes with the tensors
	raw.Labels = append(raw.Labels, labels.GetData()...)
	raw.Scores = append(raw.Scores, scores.GetData()...)
	raw.Masks = append(raw.Masks, masks.GetData()...)
	return raw, nil
}
