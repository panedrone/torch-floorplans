package handlers

import (
	"io"
	"net/url"
	"os"
	"path/filepath"
	"strconv"
	"strings"

	"github.com/gofiber/fiber/v3"

	"github.com/panedrone/torch-floorplans/goserve/config"
	"github.com/panedrone/torch-floorplans/goserve/services"
)

// AddWebAPI adds the routes of the viewer in web/ (web/src/api.js), the same as backend/handlers/h_web.py gives:
//
//	GET    /api/stages                                the training's schedule, the status bar
//	GET    /api/whoiam                                the build and what runs it
//	GET    /api/gallery-folders                       the folders the gallery is read from
//	GET    /api/gallery                               [{name, image}]
//	GET    /api/gallery/{image}                       the image itself
//	DELETE /api/gallery/{image}                       deletes the image's file
//	GET    /api/inference/by-gallery?image=[&refresh] the prediction of a gallery image (kept on disk)
//	POST   /api/inference/by-uploaded                 of an uploaded image (multipart "file" [, "save"])
//	GET    /api/inference/by-url?url=[&save]          of an image behind a URL
func AddWebAPI(app *fiber.App, galleryDirs []string) {
	api := app.Group("/api")

	api.Get("/whoiam", func(c fiber.Ctx) error {
		return c.JSON(services.WhoIAm())
	})

	api.Get("/stages", func(c fiber.Ctx) error {
		return c.JSON(services.Stages())
	})

	api.Get("/gallery-folders", func(c fiber.Ctx) error {
		out := []string{}
		for _, d := range galleryDirs {
			if abs, err := filepath.Abs(d); err == nil {
				d = abs
			}
			out = append(out, strings.ReplaceAll(d, "\\", "/"))
		}
		return c.JSON(out)
	})

	api.Get("/gallery", func(c fiber.Ctx) error {
		list, _ := services.Listing(galleryDirs)
		return c.JSON(list)
	})

	api.Get("/gallery/:image", func(c fiber.Ctx) error {
		path, err := services.PathOf(galleryDirs, imageParam(c))
		if err != nil {
			return err
		}
		f, err := os.Open(path)
		if err != nil {
			return err
		}
		st, err := f.Stat()
		if err != nil {
			f.Close()
			return err
		}
		c.Type(filepath.Ext(path))
		return c.SendStream(f, int(st.Size())) // closes the file when sent
	})

	api.Delete("/gallery/:image", func(c fiber.Ctx) error {
		if err := services.DeleteFromGallery(galleryDirs, imageParam(c)); err != nil {
			return err
		}
		return c.SendStatus(fiber.StatusNoContent)
	})

	api.Get("/inference/by-gallery", func(c fiber.Ctx) error {
		image := c.Query("image")
		path, err := services.PathOf(galleryDirs, image)
		if err != nil {
			return err
		}
		out, err := services.OfGallery(path, image, fiber.Query[bool](c, "refresh"))
		if err != nil {
			return err
		}
		return c.JSON(out)
	})

	api.Post("/inference/by-uploaded", func(c fiber.Ctx) error {
		fh, err := c.FormFile("file")
		if err != nil {
			return fiber.NewError(fiber.StatusBadRequest, "a multipart \"file\" expected")
		}
		f, err := fh.Open()
		if err != nil {
			return err
		}
		defer f.Close()
		data, err := io.ReadAll(io.LimitReader(f, config.MaxBytes))
		if err != nil {
			return err
		}
		name := fh.Filename
		if name == "" {
			name = "upload"
		}
		save, _ := strconv.ParseBool(c.FormValue("save"))
		out, err := services.OfBytes(galleryDirs, data, name, save)
		if err != nil {
			return err
		}
		return c.JSON(out)
	})

	api.Get("/inference/by-url", func(c fiber.Ctx) error {
		data, name, err := services.Download(c.Query("url"))
		if err != nil {
			return err
		}
		out, err := services.OfBytes(galleryDirs, data, name, fiber.Query[bool](c, "save"))
		if err != nil {
			return err
		}
		return c.JSON(out)
	})
}

// imageParam is the image a path names, its %-escapes read (a name with spaces, with letters of any alphabet).
func imageParam(c fiber.Ctx) string {
	raw := c.Params("image")
	if name, err := url.PathUnescape(raw); err == nil {
		return name
	}
	return raw
}
