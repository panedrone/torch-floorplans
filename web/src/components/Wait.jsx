import React, {useEffect, useState} from "react";
import {Spinner} from "react-bootstrap";

// a transparent film over the whole page while a request runs: a click goes nowhere, so impatient clicks do not
// pile up requests; a half-transparent spinner in the middle, no box and no text over the plan. It comes up after a
// moment: an answer from the cache does not flash it, and the second click of a double click on a gallery card
// still reaches the card
const DELAY_MS = 400;

export function Film({message}) {
    const [up, setUp] = useState(false);
    useEffect(() => {
        const t = setTimeout(() => setUp(true), DELAY_MS);
        return () => clearTimeout(t);
    }, []);
    if (!up) {
        return null;
    }
    return <div className="position-fixed top-0 start-0 w-100 h-100 z-3 d-flex align-items-center
                            justify-content-center" style={{cursor: "progress"}} title={message}>
        <Spinner animation="border" variant="secondary" role="status" aria-label={message}
                 style={{width: "4rem", height: "4rem", opacity: 0.5}}/>
    </div>;
}
