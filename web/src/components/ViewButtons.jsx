import React from "react";
import {Button, ButtonGroup} from "react-bootstrap";

// original | prediction: "fit" to the window, "full" size with scrolling, or hidden (null)
export const VIEWS = {
    fitFit: {label: "|<>|<>|", original: "fit", result: "fit"},
    fullFull: {label: "|>|>|", original: "full", result: "full"},
    fullNone: {label: "|>||", original: "full", result: null},
    fitNone: {label: "|<>||", original: "fit", result: null},
    noneFull: {label: "||>|", original: null, result: "full"},
};

export function ViewButtons({views, view, onView, className}) {
    return <ButtonGroup size="sm" className={className}>
        {views.map((v) =>
            <Button key={v.label} variant={v === view ? "primary" : "outline-secondary"}
                    className="font-monospace" onClick={() => onView(v)}>
                {v.label}
            </Button>
        )}
    </ButtonGroup>;
}
