import React from "react";
import {CLASS_COLORS} from "../classes.js";

const toPoints = (poly) => poly.reduce((s, v, i) => s + (i % 2 ? "," : " ") + v, "").trim();

// predict.py polygons are in the pixels of the source image, so the viewBox is the image size
export function Overlay({result}) {
    return <svg className="overlay position-absolute top-0 start-0 w-100 h-100" viewBox={`0 0 ${result.width} ${result.height}`} preserveAspectRatio="none">
        {result.objects.map((o, i) => {
            const color = CLASS_COLORS[o.class] || "#888";
            return <polygon key={i} points={toPoints(o.poly)} fill={color} stroke={color}>
                <title>{`${o.class} ${o.score.toFixed(2)}`}</title>
            </polygon>;
        })}
    </svg>;
}
