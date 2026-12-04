import React from "react";
import {CLASS_COLORS, countByClass} from "../classes.js";

export function Legend({objects}) {
    const counts = countByClass(objects);
    return <div className="d-flex flex-wrap justify-content-end gap-3 small mb-2">
        {Object.entries(counts).map(([cls, n]) =>
            <span key={cls} className={n ? "" : "text-body-tertiary"}>
                <i className="legend-swatch d-inline-block rounded-1 me-1"
                   style={{background: CLASS_COLORS[cls] || "#888"}}/>
                {cls} {n}
            </span>
        )}
    </div>;
}
