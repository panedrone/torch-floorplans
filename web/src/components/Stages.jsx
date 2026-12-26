import React from "react";
import {Badge} from "react-bootstrap";
import {fetchGalleryFolders, fetchStages} from "../api.js";
import {useAsync} from "../hooks/useAsync.js";

// pastel, one a stage in its order; the one the checkpoint stands in is outlined
const PASTEL = ["#ffd6a5", "#bbf7d0", "#fde68a", "#fbcfe8", "#ddd6fe"];

// the status bar at the foot of the window, the whole width: the training schedule as the backend gives it
// (SCHEDULE of tools/common/schedule.py) -- epochs, the layers trained, the LR ("41-169 4+ 1e-3"); the shown
// checkpoint's epoch marked, its run's folder right of them (the checkpoint's file name is in the header); at the right end the folders the
// backend reads the gallery from
export function Stages({model}) {
    const stages = useAsync(fetchStages, []);
    const folders = useAsync(fetchGalleryFolders, []);
    const list = stages.data || [];
    if (!list.length) {
        return null;
    }
    const epoch = Number(((model || "").match(/e(\d+)\.pt$/) || [])[1]) || null;
    const folder = (model || "").replace(/[^\\/]*$/, "");  // the run's folder; the checkpoint's file is in the header
    return <div className="d-flex flex-wrap align-items-center gap-1 small px-3 py-1 border-top bg-body-tertiary
                    text-body-secondary">
        {list.map((s, i) => {
            const here = epoch && epoch >= s.first && epoch <= s.last;
            return <Badge key={i} bg="" text="dark" className={`fw-normal ${here ? "fw-semibold" : ""}`}
                          style={{background: PASTEL[i % PASTEL.length],
                              outline: here ? "1px solid #6c757d" : "none"}}
                          title={here ? `the checkpoint: epoch ${epoch}` : undefined}>
                {s.first}–{s.last} {s.stage} {Number(s.lr).toExponential(0)}{here ? ` · e${epoch}` : ""}
            </Badge>;
        })}
        {folder && <span className="ms-2">{folder}</span>}
        {(folders.data || []).length > 0 && <span className="ms-auto" title="the gallery's folders">
            {folders.data.join(" · ")}</span>}
    </div>;
}
