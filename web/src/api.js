// The API of tools/serve.py. Predictions come back as tools/plan_io.py result():
// {image, width, height, model, objects: [{class, score, poly}]}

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
export function predict(request) {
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
