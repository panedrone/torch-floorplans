"""a service's errors as HTTP answers"""
from fastapi import HTTPException

from services.errors import BadRequest, NotFound


def answer(fn, *args, **kwargs):
    """fn's result; its BadRequest a 400, its NotFound a 404"""
    try:
        return fn(*args, **kwargs)
    except NotFound as e:
        raise HTTPException(404, str(e))
    except BadRequest as e:
        raise HTTPException(400, str(e))
