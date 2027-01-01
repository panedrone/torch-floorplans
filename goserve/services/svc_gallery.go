package services

import (
	"bytes"
	"fmt"
	"image"
	"image/png"
	"path/filepath"
	"regexp"
	"strings"

	"github.com/panedrone/torch-floorplans/goserve/config"
	"github.com/panedrone/torch-floorplans/goserve/store"
)

// the disk, replaced in the tests
var (
	listImages = store.ListImages
	fileExists = store.Exists
	writeFile  = store.Write
	removeFile = store.Remove
)

// GalleryImage is a row of the gallery.
type GalleryImage struct {
	Name  string `json:"name"`
	Image string `json:"image"`
}

// Listing gives the gallery's images in order and the path of each by its file name; the first folder wins on
// equal names.
func Listing(dirs []string) ([]GalleryImage, map[string]string) {
	list, paths := []GalleryImage{}, map[string]string{}
	for _, p := range listImages(dirs, config.ImageExt) {
		name := filepath.Base(p)
		if _, taken := paths[name]; taken {
			continue
		}
		paths[name] = p
		list = append(list, GalleryImage{Name: strings.TrimSuffix(name, filepath.Ext(name)), Image: name})
	}
	return list, paths
}

// PathOf gives the file of a gallery image: only one the gallery lists, so no path from a request reaches the
// disk.
func PathOf(dirs []string, image string) (string, error) {
	_, paths := Listing(dirs)
	p, ok := paths[image]
	if !ok {
		return "", &NotFound{image + " is not in the gallery"}
	}
	return p, nil
}

// DeleteFromGallery removes the image's file from its gallery folder.
func DeleteFromGallery(dirs []string, image string) error {
	p, err := PathOf(dirs, image)
	if err != nil {
		return err
	}
	return removeFile(p)
}

var notInName = regexp.MustCompile(`[^\p{L}\p{N}_.\- ]+`)

// freeName makes a file name for a saved image from the name it came with: only letters, digits, "_", ".", "-"
// and spaces are kept, and a number is added while the name is taken.
func freeName(name, ext string, taken func(string) bool) string {
	base := filepath.Base(strings.ReplaceAll(name, "\\", "/"))
	stem := strings.Trim(notInName.ReplaceAllString(strings.TrimSuffix(base, filepath.Ext(base)), "_"), " .")
	if stem == "" {
		stem = "plan"
	}
	out := stem + ext
	for i := 1; taken(out); i++ {
		out = fmt.Sprintf("%s_%d%s", stem, i, ext)
	}
	return out
}

// SaveToGallery puts an image into the first gallery folder under a free name, never over another, and gives the
// name. A file whose extension the gallery does not show is written as PNG.
func SaveToGallery(dirs []string, data []byte, pic *image.RGBA, name string) (string, error) {
	if len(dirs) == 0 {
		return "", &BadRequest{"no gallery folder to save to"}
	}
	ext := filepath.Ext(name)
	if !isIn(strings.ToLower(ext), config.ImageExt) {
		var buf bytes.Buffer
		if err := png.Encode(&buf, pic); err != nil {
			return "", err
		}
		ext, data = ".png", buf.Bytes()
	}
	_, paths := Listing(dirs)
	out := freeName(name, ext, func(n string) bool {
		_, listed := paths[n]
		return listed || fileExists(filepath.Join(dirs[0], n))
	})
	return out, writeFile(filepath.Join(dirs[0], out), data)
}
