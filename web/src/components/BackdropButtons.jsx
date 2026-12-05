import React from "react";
import {Button, ButtonGroup} from "react-bootstrap";

// how much of the drawing shows under the predicted polygons: 1 = all of it, 0 = none (the polygons alone)
export const BACKDROPS = [1, 0.5, 0.2, 0];

export function BackdropButtons({backdrop, onBackdrop}) {
    return <ButtonGroup size="sm" title="the drawing under the polygons">
        {BACKDROPS.map((b) =>
            <Button key={b} variant={b === backdrop ? "primary" : "outline-secondary"}
                    className="font-monospace" onClick={() => onBackdrop(b)}>
                {b ? `${b * 100}%` : "off"}
            </Button>
        )}
    </ButtonGroup>;
}
