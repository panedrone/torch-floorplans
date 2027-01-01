package services

import (
	"encoding/base64"
	"encoding/binary"
	"encoding/json"
	"math"
	"os"
	"sort"
	"testing"
)

// The golden runs: what OpenCV and torchvision make of the same pictures and masks, written by
// tools/inference/go_golden.py.
type golden struct {
	PolyClasses   []string   `json:"poly_classes"`
	RegionClasses []string   `json:"region_classes"`
	RegionPart    float64    `json:"region_part"`
	PolyTol       [3]float64 `json:"poly_tol"`
	Grey          [][4]int   `json:"grey"`
	Jpeg          []struct {
		Name, File, Bgr string
	} `json:"jpeg"`
	Area []struct {
		W, H, DW, DH int
		Src, Dst     string
	} `json:"area"`
	Paste []struct {
		Mask string
		Box  [4]float32
		W, H int
		Bits string
	} `json:"paste"`
	Poly []struct {
		W, H  int
		Bits  string
		Class string
		Poly  []float64
	} `json:"poly"`
}

func kept(t *testing.T) golden {
	t.Helper()
	data, err := os.ReadFile("testdata/golden.json")
	if err != nil {
		t.Fatal(err)
	}
	var g golden
	if err := json.Unmarshal(data, &g); err != nil {
		t.Fatal(err)
	}
	return g
}

func raw(t *testing.T, s string) []byte {
	t.Helper()
	b, err := base64.StdEncoding.DecodeString(s)
	if err != nil {
		t.Fatal(err)
	}
	return b
}

// a mask of the kept numbers: row after row, eight pixels a byte, the first in the high bit
func bits(t *testing.T, s string, n int) []bool {
	t.Helper()
	b := raw(t, s)
	out := make([]bool, n)
	for i := range out {
		out[i] = b[i/8]&(0x80>>(i%8)) != 0
	}
	return out
}

func area4(p []float64) float64 {
	a := 0.0
	for i := 0; i < len(p); i += 2 {
		j := (i + 2) % len(p)
		a += p[i]*p[j+1] - p[j]*p[i+1]
	}
	return math.Abs(a) / 2
}

func TestGreyAsOpenCV(t *testing.T) {
	for _, c := range kept(t).Grey {
		if got := grey(uint8(c[2]), uint8(c[1]), uint8(c[0])); int(got) != c[3] {
			t.Errorf("b g r %v: %d, OpenCV %d", c[:3], got, c[3])
		}
	}
}

// The decoders part by one level in a few samples of a plane, which a colour takes up to 1 + 1.772 times: 3 levels at
// most. The mean is held too: a shift of the whole sheet is what moves the scores.
func TestJpegAsOpenCV(t *testing.T) {
	for _, c := range kept(t).Jpeg {
		want := raw(t, c.Bgr)
		got, err := Decode(raw(t, c.File))
		if err != nil {
			t.Fatal(err)
		}
		sum, most := 0, 0
		for i, v := range want {
			d := int(got.Pix[i/3*4+2-i%3]) - int(v)
			sum += d
			most = max(most, d, -d)
		}
		if mean := float64(sum) / float64(len(want)); most > 3 || math.Abs(mean) > 0.05 {
			t.Errorf("%s: %.3f levels from OpenCV's colours in the mean, %d at most", c.Name, mean, most)
		}
	}
}

func TestResizeAreaAsOpenCV(t *testing.T) {
	for _, c := range kept(t).Area {
		want := raw(t, c.Dst)
		got := ResizeArea(Grey{W: c.W, H: c.H, Pix: raw(t, c.Src)}, c.DW, c.DH)
		off := 0
		for i := range want {
			if got.Pix[i] != want[i] {
				off++
			}
		}
		if off > 0 {
			t.Errorf("%dx%d -> %dx%d: %d of %d pixels are not OpenCV's", c.W, c.H, c.DW, c.DH, off, len(want))
		}
	}
}

func TestPasteAsTorchvision(t *testing.T) {
	for i, c := range kept(t).Paste {
		b := raw(t, c.Mask)
		mask := make([]float32, len(b)/4)
		for k := range mask {
			mask[k] = math.Float32frombits(binary.LittleEndian.Uint32(b[4*k:]))
		}
		want := bits(t, c.Bits, c.W*c.H)
		full := make([]bool, c.W*c.H)
		if m := Paste(mask, 28, c.Box, c.W, c.H); m != nil {
			for y := 0; y < m.H; y++ {
				for x := 0; x < m.W; x++ {
					if m.Pix[y*m.W+x] {
						full[(y+m.Y0)*c.W+x+m.X0] = true
					}
				}
			}
		}
		off := 0
		for k := range full {
			if full[k] != want[k] {
				off++
			}
		}
		if off > 0 {
			t.Errorf("mask %d, box %v: %d pixels are not torchvision's", i, c.Box, off)
		}
	}
}

// corners in one order, whatever corner a polygon starts from and whichever way it goes round
func ordered(p []float64) [][2]float64 {
	out := make([][2]float64, len(p)/2)
	for i := range out {
		out[i] = [2]float64{p[2*i], p[2*i+1]}
	}
	sort.Slice(out, func(i, j int) bool {
		if math.Abs(out[i][0]-out[j][0]) > 1e-3 {
			return out[i][0] < out[j][0]
		}
		return out[i][1] < out[j][1]
	})
	return out
}

func TestMaskPolyAsPlanIO(t *testing.T) {
	g := kept(t)
	rules := PolyRules{Classes: g.PolyClasses, Region: g.RegionClasses, RegionPart: g.RegionPart,
		Tol: g.PolyTol[0], TolMin: g.PolyTol[1], TolMax: g.PolyTol[2]}
	for i, c := range g.Poly {
		m := &Mask{W: c.W, H: c.H, Pix: bits(t, c.Bits, c.W*c.H)}
		got32 := MaskPoly(m, c.Class, rules)
		got := make([]float64, len(got32))
		for k, v := range got32 {
			got[k] = float64(v)
		}
		same := len(got) == len(c.Poly)
		if same {
			a, b := ordered(got), ordered(c.Poly)
			for k := range a {
				if math.Abs(a[k][0]-b[k][0]) > 0.01 || math.Abs(a[k][1]-b[k][1]) > 0.01 {
					same = false
				}
			}
		}
		if !same && len(got) == 8 && len(c.Poly) == 8 && math.Abs(area4(got)-area4(c.Poly)) < 1e-3 {
			same = true // another rectangle of the same least area: it must hold what plan_io's holds
			var theirs [8]float32
			for k, v := range c.Poly {
				theirs[k] = float32(v)
			}
			for k, on := range m.Pix {
				p := Pt{k % c.W, k / c.W}
				if on && depthInBox(theirs, p) >= -1e-3 && depthInBox([8]float32(got32), p) < -1e-3 {
					same = false
				}
			}
		}
		if !same {
			t.Errorf("mask %d (%dx%d, %s): %v, plan_io %v", i, c.W, c.H, c.Class, got, c.Poly)
		}
	}
}
