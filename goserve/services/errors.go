package services

// What a service reports to a handler, without HTTP: the handlers turn them into 400 and 404.

// BadRequest: the request cannot be done -- not an image, no gallery to save to.
type BadRequest struct{ Msg string }

func (e *BadRequest) Error() string { return e.Msg }

// NotFound: what the request names is not there.
type NotFound struct{ Msg string }

func (e *NotFound) Error() string { return e.Msg }
