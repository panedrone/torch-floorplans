// Package store is the server's disk: the gallery's files and the predictions kept between restarts.
package store

import (
	"os"
	"path/filepath"
	"strings"
)

// ListImages gives the files of the folders with one of the extensions, folder after folder, by name inside a
// folder. A folder that is not there gives nothing.
func ListImages(dirs []string, exts []string) []string {
	var out []string
	for _, d := range dirs {
		entries, err := os.ReadDir(d) // sorted by name
		if err != nil {
			continue
		}
		for _, e := range entries {
			if e.IsDir() {
				continue
			}
			ext := strings.ToLower(filepath.Ext(e.Name()))
			for _, x := range exts {
				if ext == x {
					out = append(out, filepath.Join(d, e.Name()))
					break
				}
			}
		}
	}
	return out
}

// Exists tells whether anything has the path.
func Exists(path string) bool {
	_, err := os.Stat(path)
	return err == nil
}

// Read gives a file's bytes.
func Read(path string) ([]byte, error) { return os.ReadFile(path) }

// Write puts a file into its folder, made when it is not there.
func Write(path string, data []byte) error {
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	return os.WriteFile(path, data, 0o644)
}

// Remove deletes a file.
func Remove(path string) error { return os.Remove(path) }
