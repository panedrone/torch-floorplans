package services

import (
	"image"

	"github.com/panedrone/torch-floorplans/goserve/engine"
)

// the model, replaced in the tests
var (
	runModel  = engine.Run
	modelInfo = engine.Info
)

// Detect finds the objects of a plan (predict.py detect): the picture greyed and shrunk to the model's input, the
// model run, every mask pasted into its box and made a polygon in the picture's own pixels. A class the model is
// told not to give out is dropped (docs/adr/0049).
func Detect(pic *image.RGBA) ([]Object, error) {
	meta := modelInfo()
	g, scale := Prepare(ToGrey(pic), meta.Size, meta.Neg)
	raw, err := runModel(Tensor(g), g.H, g.W)
	if err != nil {
		return nil, err
	}
	rules := PolyRules{Classes: meta.PolyClasses, Region: meta.RegionClasses, RegionPart: meta.RegionPart,
		Tol: meta.PolyTol[0], TolMin: meta.PolyTol[1], TolMax: meta.PolyTol[2]}
	objects := []Object{}
	cell := raw.Side * raw.Side
	for i := 0; i < raw.N; i++ {
		class := meta.Classes[raw.Labels[i]-1]
		if isIn(class, meta.OffClasses) {
			continue
		}
		m := Paste(raw.Masks[i*cell:(i+1)*cell], raw.Side, [4]float32(raw.Boxes[4*i:4*i+4]), g.W, g.H)
		if m == nil {
			continue
		}
		if poly := MaskPoly(m, class, rules); poly != nil {
			objects = append(objects, NewObject(class, raw.Scores[i], poly, scale))
		}
	}
	return objects, nil
}
