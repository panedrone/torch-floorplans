import React, {useState} from "react";
import {CLASS_COLORS} from "../classes.js";

const toPoints = (poly) => poly.reduce((s, v, i) => s + (i % 2 ? "," : " ") + v, "").trim();

// ray casting: is (x, y) inside the polygon [x1, y1, ... xn, yn]
function inside(poly, x, y) {
    let hit = false;
    for (let i = 0, n = poly.length / 2, j = n - 1; i < n; j = i++) {
        const [xi, yi, xj, yj] = [poly[2 * i], poly[2 * i + 1], poly[2 * j], poly[2 * j + 1]];
        if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) {
            hit = !hit;
        }
    }
    return hit;
}

// predict.py polygons are in the pixels of the source image, so the viewBox is the image size. Drawn: the objects
// from conf; under the pointer every object of the answer that holds it, the hidden ones too (the author,
// 2026-12-19: what an empty place holds and what it is torn between), the strongest first
export function Overlay({result, conf}) {
    const [tip, setTip] = useState(null); // {left, top, here: [objects]}
    function onMove(e) {
        const svg = e.currentTarget, r = svg.getBoundingClientRect();
        const x = ((e.clientX - r.left) / r.width) * result.width, y = ((e.clientY - r.top) / r.height) * result.height;
        const here = result.objects.filter((o) => inside(o.poly, x, y)).sort((a, b) => b.score - a.score);
        setTip(here.length ? {left: e.clientX - r.left + 14, top: e.clientY - r.top + 14, here} : null);
    }
    return <>
        <svg className="overlay position-absolute top-0 start-0 w-100 h-100" viewBox={`0 0 ${result.width} ${result.height}`}
             preserveAspectRatio="none" onMouseMove={onMove} onMouseLeave={() => setTip(null)}>
            {/* the whole stage catches the pointer, the hidden objects' places too */}
            <rect width={result.width} height={result.height} fill="transparent"/>
            {result.objects.filter((o) => o.score >= conf).map((o, i) => {
                const color = CLASS_COLORS[o.class] || "#888";
                return <polygon key={i} points={toPoints(o.poly)} fill={color} stroke={color}/>;
            })}
        </svg>
        {tip && <div className="overlay-tip position-absolute small font-monospace" style={{left: tip.left, top: tip.top}}>
            {tip.here.map((o, i) =>
                <div key={i} className={o.score >= conf ? "" : "text-body-tertiary"}>
                    <i className="legend-swatch d-inline-block rounded-1 me-1"
                       style={{background: CLASS_COLORS[o.class] || "#888"}}/>
                    {o.class} {o.score.toFixed(2)}
                </div>)}
        </div>}
    </>;
}
