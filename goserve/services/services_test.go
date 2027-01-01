package services

import (
	"bytes"
	"encoding/binary"
	"image"
	"image/color"
	"image/jpeg"
	"testing"

	"github.com/panedrone/torch-floorplans/goserve/engine"
)

// a model of 64 px that answers what the run gives it; put back when the run ends
func fakeModel(t *testing.T, meta engine.Meta, raw engine.Raw) {
	t.Helper()
	oldRun, oldInfo, oldPath := runModel, modelInfo, modelPath
	t.Cleanup(func() { runModel, modelInfo, modelPath = oldRun, oldInfo, oldPath })
	runModel = func(x []float32, h, w int) (engine.Raw, error) { return raw, nil }
	modelInfo = func() engine.Meta { return meta }
	modelPath = func() string { return "model.onnx" }
}

func square(side int, v float32) []float32 {
	m := make([]float32, side*side)
	for i := range m {
		m[i] = v
	}
	return m
}

func TestDetectCarriesBackToThePicture(t *testing.T) {
	meta := engine.Meta{Size: 64, Classes: []string{"wall", "fireplace"}, CocoCats: []string{"wall", "fireplace"},
		OffClasses: []string{"fireplace"}, PolyTol: [3]float64{0.15, 2, 3}}
	raw := engine.Raw{N: 2, Side: 28, Boxes: []float32{10, 20, 30, 40, 5, 5, 20, 20}, Labels: []int64{1, 2},
		Scores: []float32{0.91234, 0.8}, Masks: append(square(28, 1), square(28, 1)...)}
	fakeModel(t, meta, raw)
	objects, err := Detect(image.NewRGBA(image.Rect(0, 0, 128, 96))) // twice the model's input: shrunk by 2
	if err != nil {
		t.Fatal(err)
	}
	if len(objects) != 1 || objects[0].Class != "wall" {
		t.Fatalf("one wall expected, the fireplace not given out: %+v", objects)
	}
	o := objects[0]
	if o.Score != 0.9123 {
		t.Errorf("score %v, 0.9123 expected", o.Score)
	}
	x0, y0, x1, y1 := o.Poly[0], o.Poly[1], o.Poly[0], o.Poly[1]
	for i := 0; i < len(o.Poly); i += 2 {
		x0, y0, x1, y1 = min(x0, o.Poly[i]), min(y0, o.Poly[i+1]), max(x1, o.Poly[i]), max(y1, o.Poly[i+1])
	}
	// the box 10..30 x 20..40 of the shrunk picture, a pixel either way, twice as big in the picture itself
	for _, c := range [][2]float64{{x0, 20}, {y0, 40}, {x1, 60}, {y1, 80}} {
		if c[0] < c[1]-4 || c[0] > c[1]+4 {
			t.Errorf("the wall lies at %v %v %v %v, about 20 40 60 80 expected", x0, y0, x1, y1)
			break
		}
	}
}

func TestCocoOfAnObject(t *testing.T) {
	o := NewObject("door", 0.5, []float32{1, 1, 11, 1, 11, 6, 1, 6}, 0.5)
	c := NewCoco("folder/plan.png", 10, 20, []Object{o}, "m.onnx", "cpu", []string{"wall", "door"})
	a := c.Annotations[0]
	if a.CategoryID != 1 || a.ID != 1 || c.Images[0].FileName != "plan.png" {
		t.Errorf("ids and name: %+v %+v", a, c.Images[0])
	}
	if a.Bbox != [4]float64{2, 2, 18, 8} { // 2..22 x 2..12, cut to the picture of 20 x 10
		t.Errorf("bbox %v", a.Bbox)
	}
	if a.Area != 200 {
		t.Errorf("area %v, 200 expected", a.Area)
	}
	if len(NewCoco("p", 1, 1, nil, "m", "cpu", nil).Annotations) != 0 {
		t.Error("no objects: an empty list expected")
	}
}

func TestRoundToAsPython(t *testing.T) {
	for _, c := range [][3]float64{{0.25, 1, 0.2}, {0.35, 1, 0.3}, {2.675, 2, 2.67}, {0.91234, 4, 0.9123}, {7, 1, 7}} {
		if got := roundTo(c[0], int(c[1])); got != c[2] {
			t.Errorf("round(%v, %v) = %v, Python gives %v", c[0], c[1], got, c[2])
		}
	}
}

func TestFreeName(t *testing.T) {
	taken := map[string]bool{"plan.png": true, "plan_1.png": true}
	is := func(n string) bool { return taken[n] }
	for _, c := range [][3]string{
		{"plan.png", ".png", "plan_2.png"},
		{`C:\scans\my plan (2).JPG`, ".JPG", "my plan _2_.JPG"},
		{"../../etc/passwd", ".png", "passwd.png"},
		{"???.png", ".png", "_.png"},
		{" . .png", ".png", "plan_2.png"},
	} {
		if got := freeName(c[0], c[1], is); got != c[2] {
			t.Errorf("%q -> %q, %q expected", c[0], got, c[2])
		}
	}
}

func TestListingFirstFolderWins(t *testing.T) {
	old := listImages
	t.Cleanup(func() { listImages = old })
	listImages = func(dirs, exts []string) []string { return []string{"a/1.png", "a/2.jpg", "b/1.png", "b/3.webp"} }
	list, paths := Listing([]string{"a", "b"})
	if len(list) != 3 || list[0].Name != "1" || list[2].Image != "3.webp" || paths["1.png"] != "a/1.png" {
		t.Errorf("%v %v", list, paths)
	}
	if _, err := PathOf([]string{"a", "b"}, "../1.png"); err == nil {
		t.Error("a name the gallery does not list must not be found")
	}
}

func TestCacheKeyTellsModelsAndImagesApart(t *testing.T) {
	fakeModel(t, engine.Meta{MinConf: 0.05, PolyClasses: []string{"door"}}, engine.Raw{})
	a := cacheKey("m1", "i1")
	if a == cacheKey("m2", "i1") || a == cacheKey("m1", "i2") || a == cacheKey("latest", "i1") {
		t.Error("another model or image must be another file")
	}
	fakeModel(t, engine.Meta{MinConf: 0.05, PolyClasses: []string{"door", "door2"}}, engine.Raw{})
	if a == cacheKey("m1", "i1") {
		t.Error("another list of polygon classes must be another file")
	}
}

func TestDownloadName(t *testing.T) {
	old := httpGet
	t.Cleanup(func() { httpGet = old })
	httpGet = func(url string) ([]byte, error) { return []byte("x"), nil }
	for _, c := range [][2]string{{"https://host/a/plan.png?size=2", "plan.png"}, {"http://host/x/y.jpg", "y.jpg"}} {
		if _, name, err := Download(c[0]); err != nil || name != c[1] {
			t.Errorf("%s: %q %v, %q expected", c[0], name, err, c[1])
		}
	}
	if _, _, err := Download("file:///etc/passwd"); err == nil {
		t.Error("only http(s) must be taken")
	}
}

// a JPEG with an EXIF block that says: turned by 90 degrees (orientation 6)
func TestDecodeTurnsByExif(t *testing.T) {
	src := image.NewRGBA(image.Rect(0, 0, 16, 8))
	for i := range src.Pix {
		src.Pix[i] = 255
	}
	for y := 0; y < 8; y++ { // the left half black
		for x := 0; x < 8; x++ {
			src.Set(x, y, color.RGBA{A: 255})
		}
	}
	var buf bytes.Buffer
	if err := jpeg.Encode(&buf, src, &jpeg.Options{Quality: 95}); err != nil {
		t.Fatal(err)
	}
	tiff := []byte("MM\x00\x2a\x00\x00\x00\x08\x00\x01\x01\x12\x00\x03\x00\x00\x00\x01\x00\x06\x00\x00\x00\x00\x00\x00")
	app1 := append([]byte("Exif\x00\x00"), tiff...)
	seg := []byte{0xFF, 0xE1, 0, 0}
	binary.BigEndian.PutUint16(seg[2:], uint16(len(app1)+2))
	data := append(append(append([]byte{}, buf.Bytes()[:2]...), append(seg, app1...)...), buf.Bytes()[2:]...)
	if o := exifOrientation(data); o != 6 {
		t.Fatalf("orientation %d, 6 expected", o)
	}
	pic, err := Decode(data)
	if err != nil {
		t.Fatal(err)
	}
	if pic.Bounds().Dx() != 8 || pic.Bounds().Dy() != 16 {
		t.Fatalf("%v, 8x16 expected", pic.Bounds())
	}
	g := ToGrey(pic)
	if g.Pix[2*8+4] > 40 || g.Pix[13*8+4] < 215 { // the black half on top now
		t.Errorf("top %d, bottom %d: black on top expected", g.Pix[2*8+4], g.Pix[13*8+4])
	}
}

func TestWhoIAm(t *testing.T) {
	old := runtimeVersion
	t.Cleanup(func() { runtimeVersion = old })
	runtimeVersion = func() string { return "1.0" } // the library is not loaded here
	fakeModel(t, engine.Meta{Version: "v7", Epoch: 200}, engine.Raw{})
	if w := WhoIAm(); w.Version == nil || *w.Version != "v7" || w.Epoch != 200 || w.Runtime != "ONNX" || w.Icon != "logos/onnx.svg" {
		t.Errorf("v7, epoch 200, ONNX expected: %+v", w)
	}
	fakeModel(t, engine.Meta{}, engine.Raw{})
	if w := WhoIAm(); w.Version != nil {
		t.Errorf("a file with no version must say none, not %q", *w.Version)
	}
}
