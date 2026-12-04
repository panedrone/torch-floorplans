import {useEffect, useState} from "react";
import {galleryImageUrl} from "../api.js";

// the image of a prediction request; an object URL for an uploaded file, released when the file changes
export function useImageUrl(request) {
    const [fileUrl, setFileUrl] = useState(null);
    const file = request?.file;
    useEffect(() => {
        if (!file) {
            setFileUrl(null);
            return;
        }
        const url = URL.createObjectURL(file);
        setFileUrl(url);
        return () => URL.revokeObjectURL(url);
    }, [file]);
    if (!request) {
        return null;
    }
    return request.gallery ? galleryImageUrl(request.gallery) : request.file ? fileUrl : request.url;
}
