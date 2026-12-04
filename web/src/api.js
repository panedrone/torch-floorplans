// The API of tools/serve.py. A prediction comes back as a COCO file (tools/plan_io.py coco()): info.description is
// the checkpoint, images[0] the image, annotations the objects (category_id, score, one 4-corner segmentation).
// fromCoco() turns it into what the components draw: {image, width, height, model, objects: [{class, score, poly}]}

export function fromCoco(coco) {
    const names = Object.fromEntries(coco.categories.map((c) => [c.id, c.name]));
    const image = coco.images[0];
    return {
        image: image.file_name,
        width: image.width,
        height: image.height,
        model: coco.info.description,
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
// again (a time stamp, set by the "predict again" icon of a gallery card): the server's cached answer is not taken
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

export const requestLabel = (request) => request.gallery || request.file?.name || request.url;
