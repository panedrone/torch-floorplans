// The API of backend/ (backend/handlers/h_web.py). A prediction comes back as a COCO file (tools/common/plan_io.py coco()): info.description is
// the checkpoint, info.device where the server ran it ("cpu" | "cuda", not part of COCO), images[0] the image,
// annotations the objects (category_id, score, one 4-corner segmentation).
// fromCoco() turns it into what the components draw: {image, width, height, model, device, objects: [...]}

export function fromCoco(coco) {
    const names = Object.fromEntries(coco.categories.map((c) => [c.id, c.name]));
    const image = coco.images[0];
    return {
        image: image.file_name,
        width: image.width,
        height: image.height,
        model: coco.info.description,
        device: coco.info.device,
        objects: coco.annotations.map((a) => ({class: names[a.category_id], score: a.score, poly: a.segmentation[0]})),
    };
}

async function json(resp) {
    if (resp.ok) {
        return resp.json();
    }
    const text = await resp.text();
    let detail = text;
    try {
        detail = JSON.parse(text).detail ?? text;
    } catch {
        // not JSON
    }
    throw new Error(`${resp.status} ${resp.url}: ${typeof detail === "string" ? detail : JSON.stringify(detail)}`);
}

const get = (url) => fetch(url).then(json);
const q = encodeURIComponent;

export const galleryImageUrl = (image) => `api/gallery/${q(image)}`;

export const fetchGallery = () => get("api/gallery");

// deletes the image file from its gallery folder (204, no body)
export const deleteFromGallery = (image) =>
    fetch(`api/gallery/${q(image)}`, {method: "DELETE"}).then((resp) => resp.ok ? null : json(resp));

// request: {gallery: image} | {file: File, save} | {url: string, save}; save: also put the image into the gallery;
// again (a time stamp): a new request even for the same image; for a gallery image (the "predict again" icon of
// its card) also the server's cached answer is not taken. A URL or a file is never cached on the server
export const predict = (request) => predictCoco(request).then(fromCoco);

function predictCoco(request) {
    if (request.gallery) {
        return get(`api/inference/by-gallery?image=${q(request.gallery)}${request.again ? "&refresh=true" : ""}`);
    }
    if (request.file) {
        const body = new FormData();
        body.append("file", request.file);
        body.append("save", request.save ? "true" : "false");
        return fetch("api/inference/by-uploaded", {method: "POST", body}).then(json);
    }
    return get(`api/inference/by-url?url=${q(request.url)}${request.save ? "&save=true" : ""}`);
}

// a short name of what is predicted; for a URL the last part of its path, the name the server gives it too
export function requestLabel(request) {
    if (request.gallery || request.file) {
        return request.gallery || request.file.name;
    }
    const last = request.url.split(/[?#]/)[0].split("/").filter(Boolean).pop() || request.url;
    try {
        return decodeURIComponent(last);
    } catch {
        return last; // a stray "%"
    }
}

// the training schedule, tools/training/torch/train.py SCHEDULE: [{first, last, stage, lr}]
export const fetchStages = () => get("api/stages");
// the build that answers and what runs it: {version, epoch, runtime, runtime_version, device, model}
export const fetchWhoIAm = () => get("api/whoiam");

// the short name of the build that made a prediction: "runs/keep_v238/e200.pt" -> "v238-e200"; a path that names no
// build (the shipped weights): the server's own build when it is the server's file, else the file's name
export function buildLabel(model, who) {
    const [, version, epoch] = model.match(/_(v\d\w*)\/(?:e(\d+)|[^/]*)\.pt$/) || [];
    if (version) {
        return epoch ? `${version}-e${epoch}` : version;
    }
    return model === who.model ? serverLabel(who) : model.split("/").pop().replace(/\.\w+$/, "");
}

export const serverLabel = (who) => who.version ? `${who.version}-e${who.epoch}` : buildLabel(who.model, {});

export const fetchGalleryFolders = () => get("api/gallery-folders");
