package services

import (
	"math"
	"path/filepath"
	"strconv"
)

// Object is one thing found on a plan: its class, the score, the polygon as x, y pairs in the picture's own pixels.
type Object struct {
	Class string
	Score float64
	Poly  []float64
}

// Coco is the prediction for one picture as a COCO file (plan_io.coco): the format of the labels, with "score" in
// every annotation and the model's name in info.description; info.device is not part of COCO, the viewer shows it
// as a badge.
type Coco struct {
	Info        CocoInfo         `json:"info"`
	Images      []CocoImage      `json:"images"`
	Categories  []CocoCategory   `json:"categories"`
	Annotations []CocoAnnotation `json:"annotations"`
}

type CocoInfo struct {
	Description string `json:"description"`
	Device      string `json:"device"`
}

type CocoImage struct {
	ID       int    `json:"id"`
	FileName string `json:"file_name"`
	Width    int    `json:"width"`
	Height   int    `json:"height"`
}

type CocoCategory struct {
	ID   int    `json:"id"`
	Name string `json:"name"`
}

type CocoAnnotation struct {
	ID           int         `json:"id"`
	ImageID      int         `json:"image_id"`
	CategoryID   int         `json:"category_id"`
	Score        float64     `json:"score"`
	Bbox         [4]float64  `json:"bbox"` // x, y, width, height of the polygon, cut to the picture
	Area         float64     `json:"area"`
	Segmentation [][]float64 `json:"segmentation"` // the polygon itself (docs/adr/0020)
	IsCrowd      int         `json:"iscrowd"`
}

// round as Python's round(): to the nearest decimal of the number as written, a tie to the even digit
func roundTo(v float64, digits int) float64 {
	r, _ := strconv.ParseFloat(strconv.FormatFloat(v, 'f', digits, 64), 64)
	return r
}

// NewObject is plan_io.obj: the polygon of the picture the model saw carried back to the picture's own pixels, to
// a tenth of a pixel; the score to four places.
func NewObject(class string, score float32, poly []float32, scale float64) Object {
	p := make([]float64, len(poly))
	for i, v := range poly {
		p[i] = math.RoundToEven(float64(v)/scale*10) / 10 // numpy's round
	}
	return Object{Class: class, Score: roundTo(float64(score), 4), Poly: p}
}

// NewCoco is plan_io.coco; cats are the categories of a prediction file, their place in the list is their id.
func NewCoco(name string, h, w int, objects []Object, model, device string, cats []string) Coco {
	out := Coco{Info: CocoInfo{Description: model, Device: device},
		Images:      []CocoImage{{ID: 1, FileName: filepath.Base(name), Width: w, Height: h}},
		Annotations: []CocoAnnotation{}}
	id := map[string]int{}
	for i, c := range cats {
		id[c] = i
		out.Categories = append(out.Categories, CocoCategory{ID: i, Name: c})
	}
	for i, o := range objects {
		p := o.Poly
		n := len(p) / 2
		x0, y0, x1, y1 := p[0], p[1], p[0], p[1]
		twice := 0.0
		for k := 0; k < n; k++ {
			x, y := p[2*k], p[2*k+1]
			px, py := p[2*((k+n-1)%n)], p[2*((k+n-1)%n)+1]
			twice += x*py - px*y
			x0, y0, x1, y1 = math.Min(x0, x), math.Min(y0, y), math.Max(x1, x), math.Max(y1, y)
		}
		x0, y0, x1, y1 = math.Max(0, x0), math.Max(0, y0), math.Min(float64(w), x1), math.Min(float64(h), y1)
		out.Annotations = append(out.Annotations, CocoAnnotation{ID: i + 1, ImageID: 1, CategoryID: id[o.Class],
			Score: o.Score, Bbox: [4]float64{roundTo(x0, 1), roundTo(y0, 1), roundTo(x1-x0, 1), roundTo(y1-y0, 1)},
			Area: roundTo(math.Abs(twice)/2, 1), Segmentation: [][]float64{p}})
	}
	return out
}
