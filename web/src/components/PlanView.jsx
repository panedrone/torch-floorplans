import React from "react";
import {Card} from "react-bootstrap";
import {Overlay} from "./Overlay.jsx";
import {Legend} from "./Legend.jsx";

function Pane({mode, children}) {
    return <div className={`pane flex-fill border ${mode === "fit" ? "text-center" : "overflow-auto pane-full"}`}>
        <div className={`stage position-relative d-inline-block align-top ${mode}`}>{children}</div>
    </div>;
}

// the original image and the same image with the predicted polygons
export function PlanView({imageUrl, result, view, backdrop = 1, conf = 0}) {
    return <Card.Body>
        <Legend objects={result.objects.filter((o) => o.score >= conf)}/>
        <div className="d-flex gap-2">
            {view.original && <Pane mode={view.original}>
                <img src={imageUrl} alt={result.image} className="d-block"/>
            </Pane>}
            {view.result && <Pane mode={view.result}>
                {/* the image keeps its place when hidden: it gives the stage, and so the polygons, their size */}
                <img src={imageUrl} alt={result.image} className="d-block"
                     style={{opacity: backdrop, visibility: backdrop ? "visible" : "hidden"}}/>
                <Overlay result={result} conf={conf}/>
            </Pane>}
        </div>
    </Card.Body>;
}
