import React from "react";
import {Badge} from "react-bootstrap";
import {fetchGalleryFolders, fetchStages} from "../api.js";
import {useAsync} from "../hooks/useAsync.js";

// pastel, one a stage in its order; the one the checkpoint stands in is outlined
const PASTEL = ["#ffd6a5", "#bbf7d0", "#fde68a", "#fbcfe8", "#ddd6fe"];
// the two paths of the bar, badges as the stages are: the checkpoint's and the gallery's folders'
const PATH_CHECKPOINT = "#ddd6fe";
const PATH_GALLERY = "#bfdbfe";

// three columns, the outer two of equal width: the checkpoint's path in the middle of the bar
const COLUMNS = {display: "grid", gridTemplateColumns: "minmax(0, 1fr) auto minmax(0, 1fr)"};

// the status bar at the foot of the window, the whole width: the training schedule as the backend gives it
// (SCHEDULE of tools/common/schedule.py) -- epochs, the layers trained, the LR ("41-169 4+ 1e-3"); the shown
// checkpoint's epoch marked, its whole path in the middle, folder and file name in one piece; at the right end the
// folders the backend reads the gallery from, a badge a folder
export function Stages({model}) {
    const stages = useAsync(fetchStages, []);
    const folders = useAsync(fetchGalleryFolders, []);
    const list = stages.data || [];
    if (!list.length && !model) {
        return null;
    }
    const epoch = Number(((model || "").match(/e(\d+)\.pt$/) || [])[1]) || null;
    return <div className="align-items-center gap-2 px-3 py-1 border-top bg-body-tertiary text-body-secondary"
                style={COLUMNS}>
        <div className="d-flex flex-wrap gap-1">{list.map((s, i) => {
            const here = epoch && epoch >= s.first && epoch <= s.last;
            return <Badge key={i} bg="" text="dark" className={`fw-normal ${here ? "fw-semibold" : ""}`}
                          style={{background: PASTEL[i % PASTEL.length],
                              outline: here ? "1px solid #6c757d" : "none"}}
                          title={here ? `the checkpoint: epoch ${epoch}` : undefined}>
                {s.first}–{s.last} {s.stage} {Number(s.lr).toExponential(0)}{here ? ` · e${epoch}` : ""}
            </Badge>;
        })}</div>
        <div className="text-center">{model &&
            <Badge bg="" text="dark" className="fw-normal" style={{background: PATH_CHECKPOINT}}
                   title="the checkpoint of the shown prediction">{model}</Badge>}</div>
        <div className="d-flex flex-wrap gap-1 justify-content-end">{(folders.data || []).map((f, i) =>
            <Badge key={i} bg="" text="dark" className="fw-normal" style={{background: PATH_GALLERY}}
                   title="the gallery's folder">{f}</Badge>)}</div>
    </div>;
}
