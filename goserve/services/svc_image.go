package services

import (
	"bytes"
	"encoding/binary"
	"image"
	"image/draw"
	_ "image/jpeg" // the formats a plan comes in
	_ "image/png"
	"math"

	_ "golang.org/x/image/bmp"
	_ "golang.org/x/image/tiff"
	_ "golang.org/x/image/webp"
)

// Grey is a picture of one channel, a byte a pixel, row after row.
type Grey struct {
	W, H int
	Pix  []uint8
}

// Decode reads a picture as OpenCV's imread does in colour: three channels of 8 bits, the alpha dropped, a JPEG
// turned by its EXIF orientation. The alpha of the answer is 255 everywhere. A PNG comes out as OpenCV's to the
// bit; a JPEG within a level or two in a pixel of a hundred (the colours are libjpeg's, the decoder is Go's), a WebP within a
// level or two a pixel.
func Decode(data []byte) (*image.RGBA, error) {
	src, format, err := image.Decode(bytes.NewReader(data))
	if err != nil {
		return nil, err
	}
	b := src.Bounds()
	out := image.NewRGBA(image.Rect(0, 0, b.Dx(), b.Dy()))
	switch s := src.(type) {
	case *image.NRGBA: // the colours as stored, not multiplied by the alpha
		for y := 0; y < b.Dy(); y++ {
			copy(out.Pix[y*out.Stride:y*out.Stride+4*b.Dx()], s.Pix[y*s.Stride:y*s.Stride+4*b.Dx()])
		}
	case *image.NRGBA64:
		for y := 0; y < b.Dy(); y++ {
			for x := 0; x < b.Dx(); x++ {
				i, o := y*s.Stride+8*x, y*out.Stride+4*x
				out.Pix[o], out.Pix[o+1], out.Pix[o+2] = s.Pix[i], s.Pix[i+2], s.Pix[i+4]
			}
		}
	case *image.YCbCr:
		if format == "webp" {
			webpColours(out, s.Y, s.Cb, s.Cr, s.YStride, s.CStride)
		} else {
			jpegColours(out, s)
		}
	case *image.NYCbCrA:
		if format == "webp" {
			webpColours(out, s.Y, s.Cb, s.Cr, s.YStride, s.CStride)
		} else {
			draw.Draw(out, out.Bounds(), src, b.Min, draw.Src)
		}
	default:
		draw.Draw(out, out.Bounds(), src, b.Min, draw.Src)
	}
	for i := 3; i < len(out.Pix); i += 4 {
		out.Pix[i] = 255
	}
	if format == "jpeg" {
		out = oriented(out, exifOrientation(data))
	}
	return out, nil
}

// webpColours turns the planes of a lossy WebP into colours as libwebp does: its luma runs 16..235 and its chroma
// 16..240, where Go's own conversion takes them for a JPEG's 0..255 and gives white paper as grey 235. The chroma
// of a pixel is its 2x2 block's, not smoothed between blocks as libwebp smooths it: the grey of a pixel is the
// same either way but for the rounding.
func webpColours(out *image.RGBA, ys, us, vs []uint8, yStride, cStride int) {
	clip := func(v int) uint8 { return uint8(max(0, min(255, v>>6))) }
	w, h := out.Rect.Dx(), out.Rect.Dy()
	for row := 0; row < h; row++ {
		for x := 0; x < w; x++ {
			y := (int(ys[row*yStride+x]) * 19077) >> 8
			u, v := int(us[row/2*cStride+x/2]), int(vs[row/2*cStride+x/2])
			o := row*out.Stride + 4*x
			out.Pix[o] = clip(y + (v*26149)>>8 - 14234)
			out.Pix[o+1] = clip(y - (u*6419)>>8 - (v*13320)>>8 + 8708)
			out.Pix[o+2] = clip(y + (u*33050)>>8 - 17685)
		}
	}
}

// jpegColours turns the planes of a JPEG into colours as libjpeg does, which OpenCV reads by: the same fixed point
// rounded to the nearest, where Go's own cuts the fraction off on another scale, and the chroma smoothed between its
// samples. Go's own way makes a tinted sheet lighter by a fifth of a level all over, enough to carry a doubtful object
// over the threshold.
func jpegColours(out *image.RGBA, s *image.YCbCr) {
	clip := func(v int) uint8 { return uint8(max(0, min(255, v))) }
	w, h := out.Rect.Dx(), out.Rect.Dy()
	cb, cr := make([]uint8, w), make([]uint8, w)
	for y := 0; y < h; y++ {
		chromaRow(cb, s.Cb, s.CStride, s.SubsampleRatio, y, h)
		chromaRow(cr, s.Cr, s.CStride, s.SubsampleRatio, y, h)
		luma, row := s.Y[y*s.YStride:], out.Pix[y*out.Stride:]
		for x := 0; x < w; x++ {
			l, u, v := int(luma[x]), int(cb[x])-128, int(cr[x])-128
			row[4*x] = clip(l + (91881*v+32768)>>16)
			row[4*x+1] = clip(l + (-22554*u-46802*v+32768)>>16)
			row[4*x+2] = clip(l + (116130*u+32768)>>16)
		}
	}
}

// chromaRow is the chroma of row y of a picture h high, a value a pixel: libjpeg's "fancy upsampling", three parts of
// the nearest sample and one of the next nearest, across and down. A ratio libjpeg does not smooth is repeated.
func chromaRow(dst, plane []uint8, stride int, ratio image.YCbCrSubsampleRatio, y, h int) {
	w := len(dst)
	at := func(row, col int) int { return int(plane[row*stride+col]) }
	switch ratio {
	case image.YCbCrSubsampleRatio444:
		copy(dst, plane[y*stride:y*stride+w])
	case image.YCbCrSubsampleRatio422:
		last := (w+1)/2 - 1
		for x := range dst {
			c := x / 2
			if x%2 == 0 {
				dst[x] = uint8((3*at(y, c) + at(y, max(c-1, 0)) + 1) >> 2)
			} else {
				dst[x] = uint8((3*at(y, c) + at(y, min(c+1, last)) + 2) >> 2)
			}
		}
	case image.YCbCrSubsampleRatio420, image.YCbCrSubsampleRatio440:
		near, far, round := y/2, y/2-1, 1 // the row above for the upper half of a sample, the one below for the lower
		if y%2 == 1 {
			far, round = near+1, 2
		}
		far = max(0, min((h+1)/2-1, far))
		if ratio == image.YCbCrSubsampleRatio440 {
			for x := range dst {
				dst[x] = uint8((3*at(near, x) + at(far, x) + round) >> 2)
			}
			return
		}
		sum := func(col int) int { return 3*at(near, col) + at(far, col) }
		last := (w+1)/2 - 1
		for x := range dst {
			c := x / 2
			if x%2 == 0 {
				dst[x] = uint8((3*sum(c) + sum(max(c-1, 0)) + 8) >> 4)
			} else {
				dst[x] = uint8((3*sum(c) + sum(min(c+1, last)) + 7) >> 4)
			}
		}
	case image.YCbCrSubsampleRatio411:
		for x := range dst {
			dst[x] = plane[y*stride+x/4]
		}
	case image.YCbCrSubsampleRatio410:
		for x := range dst {
			dst[x] = plane[y/2*stride+x/4]
		}
	}
}

// exifOrientation answers the orientation tag (0x0112) of a JPEG's EXIF block, 1 when it has none.
func exifOrientation(data []byte) int {
	for i := 2; i+4 <= len(data) && data[i] == 0xFF; {
		marker, size := data[i+1], int(binary.BigEndian.Uint16(data[i+2:]))
		if marker == 0xDA || size < 2 || i+2+size > len(data) { // the picture itself begins
			break
		}
		seg := data[i+4 : i+2+size]
		i += 2 + size
		if marker != 0xE1 || len(seg) < 14 || string(seg[:6]) != "Exif\x00\x00" {
			continue
		}
		tiff := seg[6:]
		var bo binary.ByteOrder = binary.BigEndian
		if string(tiff[:2]) == "II" {
			bo = binary.LittleEndian
		}
		at := int(bo.Uint32(tiff[4:]))
		if at+2 > len(tiff) {
			return 1
		}
		n := int(bo.Uint16(tiff[at:]))
		for k := 0; k < n; k++ {
			e := at + 2 + 12*k
			if e+12 > len(tiff) {
				return 1
			}
			if bo.Uint16(tiff[e:]) == 0x0112 {
				if o := int(bo.Uint16(tiff[e+8:])); o >= 1 && o <= 8 {
					return o
				}
				return 1
			}
		}
		return 1
	}
	return 1
}

// oriented turns and mirrors a picture as its EXIF orientation asks (2..8); 1 leaves it as it is.
func oriented(src *image.RGBA, o int) *image.RGBA {
	if o < 2 || o > 8 {
		return src
	}
	w, h := src.Rect.Dx(), src.Rect.Dy()
	dw, dh := w, h
	if o >= 5 {
		dw, dh = h, w
	}
	dst := image.NewRGBA(image.Rect(0, 0, dw, dh))
	for y := 0; y < dh; y++ {
		for x := 0; x < dw; x++ {
			var sx, sy int
			switch o {
			case 2:
				sx, sy = w-1-x, y
			case 3:
				sx, sy = w-1-x, h-1-y
			case 4:
				sx, sy = x, h-1-y
			case 5:
				sx, sy = y, x
			case 6:
				sx, sy = y, h-1-x
			case 7:
				sx, sy = w-1-y, h-1-x
			case 8:
				sx, sy = w-1-y, x
			}
			copy(dst.Pix[y*dst.Stride+4*x:y*dst.Stride+4*x+4], src.Pix[sy*src.Stride+4*sx:sy*src.Stride+4*sx+4])
		}
	}
	return dst
}

// ToGrey is OpenCV's COLOR_BGR2GRAY: 0.299 R + 0.587 G + 0.114 B in 14 bits of fixed point.
func ToGrey(img *image.RGBA) Grey {
	w, h := img.Rect.Dx(), img.Rect.Dy()
	g := Grey{W: w, H: h, Pix: make([]uint8, w*h)}
	for y := 0; y < h; y++ {
		row := img.Pix[y*img.Stride:]
		for x := 0; x < w; x++ {
			g.Pix[y*w+x] = grey(row[4*x], row[4*x+1], row[4*x+2])
		}
	}
	return g
}

func grey(r, g, b uint8) uint8 {
	return uint8((int(r)*4899 + int(g)*9617 + int(b)*1868 + 8192) >> 14)
}

type areaTap struct {
	di, si int
	alpha  float32
}

// areaTaps is OpenCV's computeResizeAreaTab: the source pixels under every pixel of the answer, each with the
// share of the cell it covers.
func areaTaps(ssize, dsize int, scale float64) []areaTap {
	var tab []areaTap
	for dx := 0; dx < dsize; dx++ {
		fsx1 := float64(dx) * scale
		fsx2 := fsx1 + scale
		cell := math.Min(scale, float64(ssize)-fsx1)
		sx1, sx2 := int(math.Ceil(fsx1)), int(math.Floor(fsx2))
		sx2 = min(sx2, ssize-1)
		sx1 = min(sx1, sx2)
		if float64(sx1)-fsx1 > 1e-3 {
			tab = append(tab, areaTap{dx, sx1 - 1, float32((float64(sx1) - fsx1) / cell)})
		}
		for sx := sx1; sx < sx2; sx++ {
			tab = append(tab, areaTap{dx, sx, float32(1.0 / cell)})
		}
		if fsx2-float64(sx2) > 1e-3 {
			tab = append(tab, areaTap{dx, sx2, float32(math.Min(math.Min(fsx2-float64(sx2), 1.0), cell) / cell)})
		}
	}
	return tab
}

func roundByte(v float32) uint8 {
	return uint8(max(0, min(255, math.RoundToEven(float64(v)))))
}

// ResizeArea shrinks a picture as OpenCV's resize does with INTER_AREA: every pixel of the answer is the mean of
// the source under it. Other ways eat thin dashes and hatching when a big drawing is shrunk.
func ResizeArea(g Grey, dw, dh int) Grey {
	out := Grey{W: dw, H: dh, Pix: make([]uint8, dw*dh)}
	if g.W%dw == 0 && g.H%dh == 0 { // whole pixels under every pixel: sums of integers
		kx, ky := g.W/dw, g.H/dh
		inv := float32(1.0 / float64(kx*ky))
		for y := 0; y < dh; y++ {
			for x := 0; x < dw; x++ {
				sum := 0
				for j := 0; j < ky; j++ {
					row := g.Pix[(y*ky+j)*g.W+x*kx:]
					for i := 0; i < kx; i++ {
						sum += int(row[i])
					}
				}
				if kx == 2 && ky == 2 {
					out.Pix[y*dw+x] = uint8((sum + 2) >> 2)
				} else {
					out.Pix[y*dw+x] = roundByte(float32(sum) * inv)
				}
			}
		}
		return out
	}
	xtab := areaTaps(g.W, dw, float64(g.W)/float64(dw))
	ytab := areaTaps(g.H, dh, float64(g.H)/float64(dh))
	buf, sum := make([]float32, dw), make([]float32, dw)
	prev := ytab[0].di
	flush := func() {
		for x := 0; x < dw; x++ {
			out.Pix[prev*dw+x] = roundByte(sum[x])
		}
	}
	for _, t := range ytab {
		row := g.Pix[t.si*g.W:]
		clear(buf)
		for _, xt := range xtab {
			buf[xt.di] += float32(row[xt.si]) * xt.alpha
		}
		if t.di != prev {
			flush()
			for x := range sum {
				sum[x] = t.alpha * buf[x]
			}
			prev = t.di
		} else {
			for x := range sum {
				sum[x] += t.alpha * buf[x]
			}
		}
	}
	flush()
	return out
}

// Prepare gives the picture the model takes and the scale it was shrunk by: a sheet bigger than the input side is
// shrunk to it, a smaller one goes as it is (the black square, docs/adr/0014); neg turns it over (docs/adr/0065).
func Prepare(g Grey, size int, neg bool) (Grey, float64) {
	s := float64(size) / float64(max(g.W, g.H))
	if s < 1 {
		g = ResizeArea(g, int(math.RoundToEven(float64(g.W)*s)), int(math.RoundToEven(float64(g.H)*s)))
	} else {
		s = 1
	}
	if neg {
		pix := make([]uint8, len(g.Pix))
		for i, v := range g.Pix {
			pix[i] = 255 - v
		}
		g.Pix = pix
	}
	return g, s
}

// Tensor is the model's input: the grey picture in three channels, 0..1.
func Tensor(g Grey) []float32 {
	n := g.W * g.H
	x := make([]float32, 3*n)
	for i, v := range g.Pix {
		f := float32(v) / 255.0
		x[i], x[n+i], x[2*n+i] = f, f, f
	}
	return x
}
