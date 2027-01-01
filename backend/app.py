"""the app: the root, /dev/ (the newest checkpoint of the runs, the gallery kept out of git) and /prod/ (GitHub's
weights), each with its APIs on its own model"""
import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from checkpoints import prod_weights, run_checkpoints
from config import CKPT, DEV_GALLERY, WEB_DIST, WINFORMS_ROUTES
from engine import Engine
from handlers.h_web import add_web_api
from handlers.h_winforms import add_winforms_api


def create_app(engine, gallery_dirs):
    app = FastAPI(title="torch-floorplans", description="Walls, windows, doors and openings on floor plans")
    add_web_api(app, engine, gallery_dirs)
    add_winforms_api(app, engine)

    @app.exception_handler(Exception)
    def on_error(request, err):
        """the .NET viewer expects a 400 with a message; the viewer in web/ gets the plain 500 as before"""
        if request.url.path.startswith(WINFORMS_ROUTES):
            return JSONResponse(status_code=400, content={
                "message": f"Failed to execute: {request.method}: {request.url}. Detail: {err}"})
        return PlainTextResponse("Internal Server Error", status_code=500)

    if os.path.isdir(DEV_GALLERY):  # the viewer on the folder kept out of git; its relative api/ calls land here
        dev = FastAPI()
        dev_engine = Engine(engine.device)  # the newest checkpoint of the runs, whatever the root holds
        dev_engine.newest = True
        run = run_checkpoints()
        dev_engine.load(run[0] if run else CKPT)
        add_web_api(dev, dev_engine, [DEV_GALLERY])
        if os.path.isdir(WEB_DIST):
            dev.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")

        @app.get("/dev", include_in_schema=False)
        def dev_root():
            return RedirectResponse("/dev/")  # the viewer's relative api/ calls need the slash

        app.mount("/dev", dev, name="dev")
    pw = prod_weights()
    if pw:  # /prod/: the weights GitHub has, both APIs
        prod = FastAPI()
        prod_engine = Engine(engine.device)
        prod_engine.load(pw)
        add_web_api(prod, prod_engine, gallery_dirs)
        add_winforms_api(prod, prod_engine, fixed=True)
        prod.add_exception_handler(Exception, on_error)
        if os.path.isdir(WEB_DIST):
            prod.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")

        @app.get("/prod", include_in_schema=False)
        def prod_root():
            return RedirectResponse("/prod/")

        app.mount("/prod", prod, name="prod")
    if os.path.isdir(WEB_DIST):  # last: it takes every path the routes above leave
        app.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")
    return app
