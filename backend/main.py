"""
=== panedrone: the backend of the viewers, the inference server (FastAPI): one model, two APIs, on one port (PORT,
9003; ~~8000 for the viewer in web/ besides~~, the author 2026-12-23: one port a server). Loads a checkpoint once
and answers
  - the viewer in web/ (http://localhost:9003): the COCO JSON of tools/inference/predict.py (plan_io.coco); serves web/dist when
    it is built;
  - the .NET (WinForms) viewer (its base_url = http://localhost:9003/api/): only the routes that client calls, with the
    responses it expects (COCO JSON, category_id = index in its own 23-name class list).
API docs at /docs. A hot reload from the .NET viewer changes the model for both.
/prod/ (the author, 2026-12-23): both APIs again, /prod/api/... (the .NET viewer's base_url
http://localhost:9003/prod/api/), on the weights GitHub has -- weights/r50v2_1024.pt of origin/main as this clone
last fetched it, read from git, never from the working tree; a hot reload there changes nothing.

    python backend/main.py          on the CPU (the GPU is left to a training that may be running)
    python backend/main.py --gpu    on the GPU (CUDA); the other settings are the constants below

The model: the shipped weights (weights/r50v2_1024.pt), the ones a clone of the repository has; /dev/ (below) holds a
model of its own on the newest eNNN.pt of the working folder of checkpoints (the shipped weights when it has none).
A hot reload of the .NET viewer may pick a run's checkpoint.
The working folder is ${FP_CHECKPOINTS} (paths.json; default runs/): every run folder in it, one level down. It
stays the same from run to run: a new run is a new folder in it, and docs/adr/0016 keeps there only the runs of the
current synthetic set and the "keep" ones.

The viewer in web/ (/ shows the gallery of the repository; /dev/ the same viewer on the folder DEV_GALLERY next to the
repository, plans kept out of git, its API under /dev/api/..., on a model of its own on the newest eNNN.pt of the
runs, the working tree's viewer: a click shows the cached prediction, the re-infer button moves it to the newest
checkpoint first):
    GET  /api/whoiam                           {version, epoch, runtime, ...}: the build and what runs it
    GET  /api/gallery                          [{name, image}] of the images in the gallery folders
    GET  /api/gallery/{image}                  the image itself
    DELETE /api/gallery/{image}                deletes the image file from its gallery folder
    GET  /api/inference/by-gallery?image=...[&refresh=1]  prediction for a gallery image (cached on disk in
                                               preds_web_demo/cache/ per checkpoint and image version, so a restart
                                               does not predict again; refresh=1 predicts again)
    POST /api/inference/by-uploaded            prediction for an uploaded image (multipart "file" [, "save"])
    GET  /api/inference/by-url?url=...[&save=1] prediction for an image downloaded from a URL
    save=1 also puts the image into the first gallery folder (a free name, never overwrites)

The .NET viewer:
    POST   /api/shared                                 upload (multipart "file") -> 201, the path to pass back below
    DELETE /api/shared?rel_path=...                    deletes an uploaded image -> 204
    GET    /api/inference/by-rel-path/as-json?rel_path=...   prediction as COCO JSON, coordinates in the image
                                                       downscaled to the model input (the client's "norm size")
    GET    /api/dnn/current-model-path                 the name shown in the client's title
    GET    /api/dnn/hot-reload                         eNNN.pt of the runs in ${FP_CHECKPOINTS}, newest first, then
                                                       the shipped weights
    POST   /api/dnn/hot-reload?h5_path=...|last        loads one of them ("last" = the first)

The layers (the author, 2026-12-26: out of tools/serve.py, one file a duty; the handlers take the request
apart and give the answer back, what is reckoned lives in the services, the model and the disk below them):
    main.py                    the start: the arguments, the sockets, uvicorn
    app.py                     the app: the root, /dev/ and /prod/, each of the APIs on its model
    handlers/h_web.py          the routes of the viewer in web/
    handlers/h_winforms.py     the routes of the .NET viewer
    handlers/http.py           a service's errors as 400 / 404
    services/svc_gallery.py    the gallery: its images, saving, deleting
    services/svc_predictions.py  a prediction: of a picture, of a gallery image (cached), of an upload or a URL
    services/svc_winforms.py   the .NET viewer's pool, its checkpoints, its COCO answer
    services/errors.py         BadRequest, NotFound
    engine.py                  the one model of an app (torch lives here and in tools/common/model.py, predict.py)
    cache.py                   the predictions of gallery images kept on disk
    checkpoints.py             which checkpoints there are: the runs', the shipped, GitHub's (/prod/)
    schemas.py                 the COCO answer of the viewer in web/, for the API docs
    config.py                  the constants and the folders; tools/ on the import path
"""
import argparse
import os
import socket

import torch
import uvicorn

import config  # noqa: F401  (first: tools/ on the import path for the modules below)
from app import create_app
from config import CKPT, GALLERY, HOST, PORT
from engine import Engine


def listen(host, ports):
    """bound sockets for every address of host on every port; localhost is 127.0.0.1 and ::1 whatever the hosts
    file says (on some Linux machines it names only 127.0.0.1)"""
    socks, seen = [], set()
    hosts = ("127.0.0.1", "::1") if host == "localhost" else (host,)
    for port in ports:
        bound = 0
        for family, kind, proto, _, addr in (a for h in hosts
                                             for a in socket.getaddrinfo(h, port, type=socket.SOCK_STREAM)):
            if (family, addr[:2]) in seen:
                continue
            seen.add((family, addr[:2]))
            s = socket.socket(family, kind, proto)
            if family == socket.AF_INET6:
                s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
            if os.name != "nt":  # on Windows SO_REUSEADDR lets a second server take the port
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(addr)
            except OSError as e:  # no IPv6 on this machine, ...
                s.close()
                print(f"not listening on {addr[0]}:{port}: {e}")
                continue
            socks.append(s)
            bound += 1
        if not bound:
            raise SystemExit(f"cannot listen on {host}:{port}")
    return socks


def main():
    ap = argparse.ArgumentParser(description="the inference server of the viewer in web/ and the .NET viewer")
    ap.add_argument("--gpu", action="store_true", help="run the model on the GPU (CUDA); default: the CPU")
    args = ap.parse_args()
    if args.gpu and not torch.cuda.is_available():
        raise SystemExit("--gpu: CUDA is not available to this torch (a CPU build, or no driver)")
    engine = Engine("cuda" if args.gpu else "cpu")
    engine.load(CKPT)
    app = create_app(engine, GALLERY)
    print(f"the viewer in web/: http://{HOST}:{PORT}, the .NET viewer: http://{HOST}:{PORT}/api/, "
          f"GitHub's weights: /prod/")
    uvicorn.Server(uvicorn.Config(app)).run(sockets=listen(HOST, (PORT,)))


if __name__ == "__main__":
    main()
