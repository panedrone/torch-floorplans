import React from "react";
import {Badge, Button, Card} from "react-bootstrap";
import {VIEWS, ViewButtons} from "./ViewButtons.jsx";
import {BackdropButtons} from "./BackdropButtons.jsx";
import {ConfSlider} from "./ConfSlider.jsx";

// three columns, the outer two of equal width: the title sits in the middle of the header, not in the middle of
// what the two button groups (of different widths) leave; an outer column never gets narrower than its buttons
const COLUMNS = {
    display: "grid",
    gridTemplateColumns: "minmax(max-content, 1fr) minmax(0, auto) minmax(max-content, 1fr)",
};

// onAgain: the plan through the current checkpoint once more (a gallery plan only); it sits after the badges,
// far from the delete icons of the gallery cards
export function Toolbar({result, view, onView, backdrop, onBackdrop, onAgain, conf, onConf}) {
    // pastel, as the stages in the status bar: one colour a badge
    const badge = (background) => ({pill: true, bg: "", text: "dark", className: "fw-normal", style: {background}});
    return <Card.Header className="align-items-center gap-2" style={COLUMNS}>
        <div className="d-flex justify-content-start">
            <ViewButtons views={[VIEWS.fitFit, VIEWS.fullFull, VIEWS.fullNone, VIEWS.fitNone]} view={view}
                         onView={onView}/>
        </div>
        <div className="d-flex flex-wrap align-items-center justify-content-center gap-2">
            <h5 className="mb-0">{result.image}</h5>
            <Badge {...badge("#fbcfe8")}>{result.objects.filter((o) => o.score >= conf).length} objects</Badge>
            <Badge {...badge("#bbf7d0")}>{result.width} x {result.height}</Badge>
            <h5 className="mb-0" title={result.model}>{(result.model || "").split(/[\\/]/).pop()}</h5>
            {result.device && <Badge {...badge("#fde68a")} title="where the server runs the model">
                {result.device === "cuda" ? "GPU" : "CPU"}</Badge>}
            {onAgain && <Button variant="outline-secondary" size="sm" className="py-0" onClick={onAgain}
                                title="Predict again with the server's checkpoint">↻</Button>}
        </div>
        <div className="d-flex justify-content-end gap-2">
            {view.result && <ConfSlider conf={conf} onConf={onConf}/>}
            {view.result && <BackdropButtons backdrop={backdrop} onBackdrop={onBackdrop}/>}
            <ViewButtons views={[VIEWS.fitFit, VIEWS.noneFull]} view={view} onView={onView}/>
        </div>
    </Card.Header>;
}
