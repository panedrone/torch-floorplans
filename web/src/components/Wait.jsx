import React, {useEffect, useState} from "react";
import {Spinner} from "react-bootstrap";

// a transparent film over the whole page while a request runs: a click goes nowhere, so impatient clicks do not
// pile up requests; a half-transparent spinner in the middle of the drawing area (areaRef, the column of the plans;
// the whole window without it), no box and no text over the plan. It comes up after a moment: an answer from the
// cache does not flash it, and the second click of a double click on a gallery card still reaches the card
const DELAY_MS = 400;

function rectOf(el) {
    if (!el) {
        return null;
    }
    const r = el.getBoundingClientRect();
    return {left: r.left, top: r.top, width: r.width, height: r.height};
}

export function Film({message, areaRef}) {
    const [up, setUp] = useState(false);
    const [area, setArea] = useState(null);
    useEffect(() => {
        const t = setTimeout(() => setUp(true), DELAY_MS);
        return () => clearTimeout(t);
    }, []);
    useEffect(() => {
        if (!up) {
            return;
        }
        const measure = () => setArea(rectOf(areaRef?.current));
        measure();
        window.addEventListener("resize", measure);
        return () => window.removeEventListener("resize", measure);
    }, [up, areaRef]);
    if (!up) {
        return null;
    }
    return <div className="position-fixed top-0 start-0 w-100 h-100 z-3" style={{cursor: "progress"}}
                title={message}>
        <div className="position-absolute d-flex align-items-center justify-content-center"
             style={area || {left: 0, top: 0, width: "100%", height: "100%"}}>
            <Spinner animation="border" variant="secondary" role="status" aria-label={message}
                     style={{width: "4rem", height: "4rem", opacity: 0.5}}/>
        </div>
    </div>;
}
