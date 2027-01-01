// Package config holds the server's constants and the folders of the repository it serves from.
package config

import (
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"
)

const (
	// Port is this server's own: the Python server (backend/) keeps 9003, the two run side by side.
	Port     = 9004
	MaxBytes = 50 * 1024 * 1024 // an upload, a download
	Device   = "cpu"            // the viewer's badge
	// Model is the ONNX file served when ${FP_ONNX} names no other (tools/inference/export_onnx.py writes it).
	Model = "exported/r50v2_1024.onnx"
)

// ImageExt are the files a gallery shows (plan_io.IMAGE_EXT).
var ImageExt = []string{".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}

var root string

// Init finds the repository: ${FP_ROOT}, else the nearest folder up from the working one that holds
// paths.example.json.
func Init() error {
	if r := os.Getenv("FP_ROOT"); r != "" {
		root = r
		return nil
	}
	dir, err := os.Getwd()
	if err != nil {
		return err
	}
	for {
		if _, err := os.Stat(filepath.Join(dir, "paths.example.json")); err == nil {
			root = dir
			return nil
		}
		up := filepath.Dir(dir)
		if up == dir {
			return errors.New("the repository is not found up from the working folder: start the server inside it or set FP_ROOT")
		}
		dir = up
	}
}

// Root is the repository's folder.
func Root() string { return root }

// Value is a setting that differs between machines, as tools/common/paths.py reads it: the environment variable of
// the name, else the name in paths.json of the repository (a relative path there is taken from the repository).
func Value(name string) (string, bool) {
	if v := os.Getenv(name); v != "" {
		return v, true
	}
	data, err := os.ReadFile(filepath.Join(root, "paths.json"))
	if err != nil {
		return "", false
	}
	var all map[string]any
	if json.Unmarshal(data, &all) != nil {
		return "", false
	}
	v, ok := all[name].(string)
	if !ok || v == "" {
		return "", false
	}
	if !filepath.IsAbs(v) {
		v = filepath.Join(root, v)
	}
	return v, true
}

// WebDist is the built viewer.
func WebDist() string { return filepath.Join(root, "web", "dist") }

// Gallery are the folders the viewer's gallery is read from; the first also receives saved images.
func Gallery() []string { return []string{filepath.Join(root, "preds_web_demo", "commons")} }

// PredCache keeps the predictions of gallery images across restarts (git-ignored). Not the Python server's
// folder: the two keep their answers apart.
func PredCache() string { return filepath.Join(root, "preds_web_demo", "cache_onnx") }

// Rel is a path as the viewer shows it: from the repository, with forward slashes.
func Rel(path string) string {
	if r, err := filepath.Rel(root, path); err == nil {
		path = r
	}
	return strings.ReplaceAll(path, "\\", "/")
}
