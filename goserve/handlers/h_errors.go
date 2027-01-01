// Package handlers is the transport: a request taken apart, a service called, its answer given back.
package handlers

import (
	"errors"
	"log"

	"github.com/gofiber/fiber/v3"

	"github.com/panedrone/torch-floorplans/goserve/services"
)

// OnError turns what a handler returned into the answer: a service's BadRequest a 400, its NotFound a 404, both
// as {"detail": ...}, the shape the viewer reads; anything else a plain 500, written to the log.
func OnError(c fiber.Ctx, err error) error {
	var bad *services.BadRequest
	var missing *services.NotFound
	var fe *fiber.Error
	switch {
	case errors.As(err, &bad):
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"detail": bad.Msg})
	case errors.As(err, &missing):
		return c.Status(fiber.StatusNotFound).JSON(fiber.Map{"detail": missing.Msg})
	case errors.As(err, &fe):
		return c.Status(fe.Code).JSON(fiber.Map{"detail": fe.Message})
	}
	log.Printf("%s %s: %v", c.Method(), c.Path(), err)
	return c.Status(fiber.StatusInternalServerError).SendString("Internal Server Error")
}
