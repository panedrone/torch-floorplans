"""what a service reports to a handler, without HTTP: the handlers turn them into 400 and 404"""


class BadRequest(ValueError):
    """the request cannot be done: not an image, no gallery to save to, a path outside the pool -> 400"""


class NotFound(LookupError):
    """what the request names is not there -> 404"""
