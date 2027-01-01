"""the routes of the .NET (WinForms) viewer: only what that client calls, with the answers it expects"""
from fastapi import File, UploadFile

from handlers.http import answer
from services import svc_winforms


def add_winforms_api(app, engine, fixed=False):
    """fixed: /prod/ -- the hot reload lists only the model held and loads nothing"""
    tags = [".NET viewer"]

    @app.get("/api/dnn/current-model-path", tags=tags)
    def current_model_path():
        return engine.winforms_name

    @app.get("/api/dnn/hot-reload", tags=tags)
    def list_checkpoints():
        return svc_winforms.listed(engine, fixed)

    @app.post("/api/dnn/hot-reload", tags=tags)
    def hot_reload(h5_path: str):  # parameter name kept for the client
        return answer(svc_winforms.hot_reload, engine, fixed, h5_path)

    @app.post("/api/shared", status_code=201, tags=tags)
    def upload(file: UploadFile = File(...)):
        return svc_winforms.upload(file.file, file.filename)

    @app.delete("/api/shared", status_code=204, tags=tags)
    def delete(rel_path: str):
        answer(svc_winforms.delete, rel_path)

    @app.get("/api/inference/by-rel-path/as-json", tags=tags)
    def infer(rel_path: str):
        return answer(svc_winforms.infer, engine, rel_path)
