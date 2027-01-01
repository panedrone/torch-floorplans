package services

import (
	"math"
	"sort"
)

// Pt is a pixel of a mask.
type Pt struct{ X, Y int }

// Mask is a binary mask with the place of its top left corner in the picture.
type Mask struct {
	X0, Y0, W, H int
	Pix          []bool
}

// PolyRules is how a mask becomes the polygon given out (docs/adr/0020, 0021): the classes given out as polygons
// (the rest as the rotated rectangle), the tolerance as a share of the rectangle's short side, in px at least and
// at most. They come with the model (engine.Meta), written there by the export from plan_io.
type PolyRules struct {
	Classes             []string
	Region              []string // of them the ones given out as the convex hull of the mask (docs/adr/0105)
	RegionPart          float64  // a piece of the mask with fewer border points than this share of its largest is left out
	Tol, TolMin, TolMax float64
}

// Paste puts the mask the model gives for a box (side x side probabilities) into the picture as torchvision's
// paste_masks_in_image does: the mask grown by a pixel of zeros, its box grown in the same proportion and cut to
// whole pixels, the mask stretched over it bilinearly; 0.5 and above is the object. The answer is the part within
// the picture, nil when nothing of the box is there.
func Paste(mask []float32, side int, box [4]float32, imW, imH int) *Mask {
	grow := float32(float64(side+2) / float64(side))
	wHalf, hHalf := (box[2]-box[0])*0.5*grow, (box[3]-box[1])*0.5*grow
	xc, yc := (box[2]+box[0])*0.5, (box[3]+box[1])*0.5
	bx0, by0, bx1, by1 := int(xc-wHalf), int(yc-hHalf), int(xc+wHalf), int(yc+hHalf)
	w, h := max(bx1-bx0+1, 1), max(by1-by0+1, 1)
	x0, y0, x1, y1 := max(bx0, 0), max(by0, 0), min(bx1+1, imW), min(by1+1, imH)
	if x1 <= x0 || y1 <= y0 {
		return nil
	}
	in := side + 2
	grown := make([]float32, in*in)
	for y := 0; y < side; y++ {
		copy(grown[(y+1)*in+1:(y+1)*in+1+side], mask[y*side:(y+1)*side])
	}
	type tap struct {
		i0, i1 int
		l0, l1 float32
	}
	taps := func(out int) []tap { // PyTorch's bilinear, align_corners=False
		t := make([]tap, out)
		scale := float32(in) / float32(out)
		for d := range t {
			src := scale*(float32(d)+0.5) - 0.5
			if src < 0 {
				src = 0
			}
			i0 := int(src)
			i1 := i0
			if i0 < in-1 {
				i1 = i0 + 1
			}
			l1 := src - float32(i0)
			t[d] = tap{i0, i1, 1 - l1, l1}
		}
		return t
	}
	xt, yt := taps(w), taps(h)
	m := &Mask{X0: x0, Y0: y0, W: x1 - x0, H: y1 - y0}
	m.Pix = make([]bool, m.W*m.H)
	for y := y0; y < y1; y++ {
		ty := yt[y-by0]
		r0, r1 := grown[ty.i0*in:], grown[ty.i1*in:]
		for x := x0; x < x1; x++ {
			tx := xt[x-bx0]
			v := ty.l0*(tx.l0*r0[tx.i0]+tx.l1*r0[tx.i1]) + ty.l1*(tx.l0*r1[tx.i0]+tx.l1*r1[tx.i1])
			m.Pix[(y-y0)*m.W+(x-x0)] = v >= 0.5
		}
	}
	return m
}

// the eight neighbours by OpenCV's chain codes: 0 east, then against the clock on the screen
var chain = [8]Pt{{1, 0}, {1, -1}, {0, -1}, {-1, -1}, {-1, 0}, {-1, 1}, {0, 1}, {1, 1}}

// Contours gives the outer border of every 8-connected blob of a mask, as OpenCV's findContours does with
// CHAIN_APPROX_SIMPLE: only the points where the border turns. The blobs come in the order a scan by rows meets
// them.
func Contours(m *Mask) [][]Pt {
	w, h := m.W+2, m.H+2 // a frame of zeros round the mask
	g := make([]bool, w*h)
	for y := 0; y < m.H; y++ {
		copy(g[(y+1)*w+1:(y+1)*w+1+m.W], m.Pix[y*m.W:(y+1)*m.W])
	}
	seen := make([]bool, w*h)
	at := func(p Pt) bool { return g[p.Y*w+p.X] }
	var out [][]Pt
	var stack []Pt
	for y := 1; y <= m.H; y++ {
		for x := 1; x <= m.W; x++ {
			if !g[y*w+x] || seen[y*w+x] {
				continue
			}
			start := Pt{x, y}
			out = append(out, border(start, at))
			seen[y*w+x] = true // the whole blob is met: its border is not followed twice
			stack = append(stack[:0], start)
			for len(stack) > 0 {
				p := stack[len(stack)-1]
				stack = stack[:len(stack)-1]
				for _, d := range chain {
					q := Pt{p.X + d.X, p.Y + d.Y}
					if g[q.Y*w+q.X] && !seen[q.Y*w+q.X] {
						seen[q.Y*w+q.X] = true
						stack = append(stack, q)
					}
				}
			}
		}
	}
	return out
}

// border follows the outer border of the blob whose first pixel in a scan by rows is start (OpenCV's
// icvFetchContour); the answer is in the mask's own pixels, without the frame.
func border(start Pt, at func(Pt) bool) []Pt {
	step := func(p Pt, s int) Pt { return Pt{p.X + chain[s&7].X, p.Y + chain[s&7].Y} }
	s := 4
	var first Pt
	for {
		s = (s - 1) & 7
		first = step(start, s)
		if at(first) || s == 4 {
			break
		}
	}
	if s == 4 && !at(first) {
		return []Pt{{start.X - 1, start.Y - 1}} // a blob of one pixel
	}
	var out []Pt
	cur, prev := start, s^4
	for {
		var next Pt
		for {
			s++
			next = step(cur, s)
			if at(next) {
				break
			}
		}
		s &= 7
		if s != prev {
			out = append(out, Pt{cur.X - 1, cur.Y - 1})
			prev = s
		}
		if next == start && cur == first {
			break
		}
		cur = next
		s = (s + 4) & 7
	}
	return out
}

// ContourArea is the area inside a closed line through the points.
func ContourArea(c []Pt) float64 {
	a := 0
	for i, p := range c {
		q := c[(i+1)%len(c)]
		a += p.X*q.Y - q.X*p.Y
	}
	return math.Abs(float64(a)) / 2
}

// hullInOrder is the convex hull from the corner cv2.convexHull starts it at: ApproxPoly's answer hangs on the start.
// That is the rightmost (of them the lowest) corner, but where the hull goes through the points in their own order, up
// or down, it starts at the first of them, or the last.
func hullInOrder(pts []Pt) []Pt {
	h := hull(pts)
	n := len(h)
	if n < 3 {
		return h
	}
	at := map[Pt]int{}
	for i, p := range pts {
		if _, ok := at[p]; !ok {
			at[p] = i
		}
	}
	turned := func(from int) []Pt { return append(append([]Pt(nil), h[from:]...), h[:from]...) }
	right, first, last, up := 0, 0, 0, 0
	for i, p := range h {
		if p.X > h[right].X || p.X == h[right].X && p.Y > h[right].Y {
			right = i
		}
		if at[p] < at[h[first]] {
			first = i
		}
		if at[p] > at[h[last]] {
			last = i
		}
		if at[p] < at[h[(i+1)%n]] {
			up++
		}
	}
	switch {
	case up == n-1: // the order of the points, one step back to the first
		return turned(first)
	case up == 1: // against it
		return turned(last)
	}
	return turned(right)
}

func cross(o, a, b Pt) int { return (a.X-o.X)*(b.Y-o.Y) - (a.Y-o.Y)*(b.X-o.X) }

// hull is the convex hull of the points, no three of its corners on a line.
func hull(pts []Pt) []Pt {
	p := append([]Pt(nil), pts...)
	sort.Slice(p, func(i, j int) bool { return p[i].X < p[j].X || p[i].X == p[j].X && p[i].Y < p[j].Y })
	n := 0
	for i := range p { // no point twice
		if i == 0 || p[i] != p[i-1] {
			p[n] = p[i]
			n++
		}
	}
	p = p[:n]
	if n < 3 {
		return p
	}
	var h []Pt
	for i := 0; i < n; i++ {
		for len(h) >= 2 && cross(h[len(h)-2], h[len(h)-1], p[i]) <= 0 {
			h = h[:len(h)-1]
		}
		h = append(h, p[i])
	}
	lower := len(h) + 1
	for i := n - 2; i >= 0; i-- {
		for len(h) >= lower && cross(h[len(h)-2], h[len(h)-1], p[i]) <= 0 {
			h = h[:len(h)-1]
		}
		h = append(h, p[i])
	}
	return h[:len(h)-1]
}

// MinAreaRect is the rotated rectangle of the least area round the points (OpenCV's minAreaRect with boxPoints):
// its four corners as x, y pairs, and its short side. One of its sides lies along a side of the convex hull; where
// several rectangles are the least, the one OpenCV picks is not followed.
func MinAreaRect(pts []Pt) (box [8]float32, short float64) {
	h := hull(pts)
	switch len(h) {
	case 1:
		for i := 0; i < 8; i += 2 {
			box[i], box[i+1] = float32(h[0].X), float32(h[0].Y)
		}
		return box, 0
	case 2:
		a, b := h[0], h[1]
		return [8]float32{float32(a.X), float32(a.Y), float32(a.X), float32(a.Y),
			float32(b.X), float32(b.Y), float32(b.X), float32(b.Y)}, 0
	}
	best := math.Inf(1)
	var bu, bn [2]float64 // the best side's direction and the normal to it
	var lim [4]float64    // along: least, most; across: least, most
	for i, a := range h {
		b := h[(i+1)%len(h)]
		dx, dy := float64(b.X-a.X), float64(b.Y-a.Y)
		l := math.Hypot(dx, dy)
		ux, uy := dx/l, dy/l
		u0, u1, n0, n1 := math.Inf(1), math.Inf(-1), math.Inf(1), math.Inf(-1)
		for _, p := range h {
			pu := float64(p.X)*ux + float64(p.Y)*uy
			pn := -float64(p.X)*uy + float64(p.Y)*ux
			u0, u1, n0, n1 = math.Min(u0, pu), math.Max(u1, pu), math.Min(n0, pn), math.Max(n1, pn)
		}
		if area := (u1 - u0) * (n1 - n0); area < best {
			best, bu, bn, lim = area, [2]float64{ux, uy}, [2]float64{-uy, ux}, [4]float64{u0, u1, n0, n1}
		}
	}
	for i, c := range [4][2]float64{{lim[0], lim[2]}, {lim[1], lim[2]}, {lim[1], lim[3]}, {lim[0], lim[3]}} {
		box[2*i] = float32(c[0]*bu[0] + c[1]*bn[0])
		box[2*i+1] = float32(c[0]*bu[1] + c[1]*bn[1])
	}
	return box, math.Min(lim[1]-lim[0], lim[3]-lim[2])
}

// depthInBox is how deep a point lies inside the rectangle: its distance to the nearest side, negative outside
// (OpenCV's pointPolygonTest with the distance measured).
func depthInBox(box [8]float32, p Pt) float64 {
	px, py := float64(p.X), float64(p.Y)
	least := math.Inf(1)
	inside := false
	for i := 0; i < 4; i++ {
		ax, ay := float64(box[2*i]), float64(box[2*i+1])
		bx, by := float64(box[(2*i+2)%8]), float64(box[(2*i+3)%8])
		dx, dy := bx-ax, by-ay
		t := 0.0
		if l := dx*dx + dy*dy; l > 0 {
			t = math.Max(0, math.Min(1, ((px-ax)*dx+(py-ay)*dy)/l))
		}
		least = math.Min(least, math.Hypot(px-(ax+t*dx), py-(ay+t*dy)))
		if (ay > py) != (by > py) && px < ax+(py-ay)*dx/dy {
			inside = !inside
		}
	}
	if inside {
		return least
	}
	return -least
}

// ApproxPoly simplifies a closed line through the points so that none of them is farther than eps from it
// (OpenCV's approxPolyDP, closed: Douglas-Peucker from two far points, then the points on almost straight lines
// taken out).
func ApproxPoly(src []Pt, eps float64) []Pt {
	n := len(src)
	if n == 0 {
		return nil
	}
	eps *= eps
	type span struct{ start, end int }
	var stack []span
	var dst []Pt
	sq := func(a, b Pt) float64 {
		dx, dy := float64(b.X-a.X), float64(b.Y-a.Y)
		return dx*dx + dy*dy
	}
	pos, far, small := 0, 0, false
	for it := 0; it < 3; it++ { // two points about the farthest from each other
		pos = (pos + far) % n
		most := 0.0
		for j := 1; j < n; j++ {
			if d := sq(src[pos], src[(pos+j)%n]); d > most {
				most, far = d, j
			}
		}
		small = most <= eps
	}
	if small {
		dst = append(dst, src[pos])
	} else {
		other := (far + pos) % n
		stack = append(stack, span{other, pos}, span{pos, other})
	}
	for len(stack) > 0 {
		s := stack[len(stack)-1]
		stack = stack[:len(stack)-1]
		a, b := src[s.start], src[s.end]
		small, split := true, s.start
		if i := (s.start + 1) % n; i != s.end {
			dx, dy := float64(b.X-a.X), float64(b.Y-a.Y)
			most := 0.0
			for ; i != s.end; i = (i + 1) % n {
				if d := math.Abs(float64(src[i].Y-a.Y)*dx - float64(src[i].X-a.X)*dy); d > most {
					most, split = d, i
				}
			}
			small = most*most <= eps*(dx*dx+dy*dy)
		}
		if small {
			dst = append(dst, a)
		} else {
			stack = append(stack, span{split, s.end}, span{s.start, split})
		}
	}
	count, kept := len(dst), len(dst)
	rd := count - 1
	read := func() Pt {
		p := dst[rd]
		rd = (rd + 1) % count
		return p
	}
	a := read()
	wr := rd
	p := read()
	for i := 0; i < count && kept > 2; i++ {
		b := read()
		dx, dy := float64(b.X-a.X), float64(b.Y-a.Y)
		d := math.Abs(float64(p.X-a.X)*dy - float64(p.Y-a.Y)*dx)
		along := float64(p.X-a.X)*float64(b.X-p.X) + float64(p.Y-a.Y)*float64(b.Y-p.Y)
		if d*d <= 0.5*eps*(dx*dx+dy*dy) && dx != 0 && dy != 0 && along >= 0 {
			kept--
			dst[wr], a = b, b
			wr = (wr + 1) % count
			p = read()
			i++
			continue
		}
		dst[wr], a = p, p
		wr = (wr + 1) % count
		p = b
	}
	return dst[:kept]
}

// MaskPoly is the polygon of a mask's largest blob as x, y pairs in the picture's pixels, nil for an empty mask
// (plan_io.mask_poly, docs/adr/0020, 0021 and 0105): the rotated rectangle for a class not given out as a polygon, and
// for one that is when no point of the blob's border lies deeper inside the rectangle than the tolerance; else the
// border simplified with the same tolerance.
func MaskPoly(m *Mask, class string, rules PolyRules) []float32 {
	cs := Contours(m)
	if len(cs) == 0 {
		return nil
	}
	c, most := cs[len(cs)-1], -1.0
	for i := len(cs) - 1; i >= 0; i-- { // OpenCV lists the blobs from the last met to the first
		if a := ContourArea(cs[i]); a > most {
			c, most = cs[i], a
		}
	}
	region := isIn(class, rules.Region)
	if region { // the lines of a mask may come in pieces: the hull round them all
		least := rules.RegionPart * float64(len(c))
		var all []Pt
		for i := len(cs) - 1; i >= 0; i-- {
			if float64(len(cs[i])) >= least {
				all = append(all, cs[i]...)
			}
		}
		c = hullInOrder(all)
	}
	box, short := MinAreaRect(c)
	poly := box[:]
	if isIn(class, rules.Classes) {
		tol := math.Min(rules.TolMax, math.Max(rules.TolMin, rules.Tol*short))
		deep := math.Inf(-1)
		for _, p := range c {
			deep = math.Max(deep, depthInBox(box, p))
		}
		if deep > tol || region && ContourArea(c) <= 0.9*boxArea(box) { // a triangle's corners all lie on its
			// rectangle's edges, and it is no rectangle
			if ap := ApproxPoly(c, tol); len(ap) >= 4 {
				poly = make([]float32, 0, 2*len(ap))
				for _, p := range ap {
					poly = append(poly, float32(p.X), float32(p.Y))
				}
			}
		}
	}
	out := make([]float32, len(poly))
	for i := 0; i < len(poly); i += 2 {
		out[i], out[i+1] = poly[i]+float32(m.X0), poly[i+1]+float32(m.Y0)
	}
	return out
}

// boxArea is the area of a rectangle of four corners.
func boxArea(b [8]float32) float64 {
	return math.Hypot(float64(b[2]-b[0]), float64(b[3]-b[1])) * math.Hypot(float64(b[4]-b[2]), float64(b[5]-b[3]))
}

func isIn(s string, list []string) bool {
	for _, v := range list {
		if v == s {
			return true
		}
	}
	return false
}
