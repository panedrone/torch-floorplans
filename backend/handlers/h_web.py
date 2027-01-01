"""the routes of the viewer in web/: the request taken apart, a service called, its answer given back"""
import os

from fastapi import File, Form, UploadFile
from fastapi.responses import FileResponse

import schedule
from config import MAX_BYTES
from handlers.http import answer
from schemas import CocoPrediction
from services import svc_gallery, svc_predictions


def add_web_api(app, engine, gallery_dirs):
    @app.get("/api/whoiam", tags=["Model"])
    def whoiam():
        """the build that answers and what runs it: {version, epoch, runtime, runtime_version, device, model,
        icon}, icon: the path of the runtime's logo from the page's root"""
        return engine.whoiam()

    @app.get("/api/stages", tags=["Model"])
    def training_stages():
        """the training's schedule as tools/common/schedule.py has it, its one place: [{first, last, stage, lr}], the LR
        before the scale by the batch; the viewer's status bar"""
        return schedule.stages()

    @app.get("/api/gallery-folders", tags=["Gallery"])
    def gallery_folders():
        """the folders this viewer's gallery is read from, the first also takes saved images; the status bar"""
        return [os.path.abspath(d).replace("\\", "/") for d in gallery_dirs]

    @app.get("/api/gallery", tags=["Gallery"])
    def list_gallery():
        return [{"name": os.path.splitext(n)[0], "image": n} for n in svc_gallery.listing(gallery_dirs)]

    @app.get("/api/gallery/{image}", tags=["Gallery"])
    def gallery_image(image: str):
        return FileResponse(answer(svc_gallery.path_of, gallery_dirs, image))

    @app.delete("/api/gallery/{image}", tags=["Gallery"], status_code=204)
    def delete_from_gallery(image: str):
        answer(svc_gallery.delete, gallery_dirs, image)

    @app.get("/api/inference/by-gallery", tags=["Inference"], response_model=CocoPrediction)
    def by_gallery(image: str, refresh: bool = False):
        path = answer(svc_gallery.path_of, gallery_dirs, image)
        return answer(svc_predictions.of_gallery, engine, path, image, refresh)

    @app.post("/api/inference/by-uploaded", tags=["Inference"], response_model=CocoPrediction)
    def by_uploaded(file: UploadFile = File(...), save: bool = Form(False)):
        return answer(svc_predictions.of_bytes, engine, gallery_dirs, file.file.read(MAX_BYTES),
                      file.filename or "upload", save)

    @app.get("/api/inference/by-url", tags=["Inference"], response_model=CocoPrediction)
    def by_url(url: str, save: bool = False):
        data, name = answer(svc_predictions.download, url)
        return answer(svc_predictions.of_bytes, engine, gallery_dirs, data, name, save)
