import React from "react";
import {Badge, Card} from "react-bootstrap";
import {VIEWS, ViewButtons} from "./ViewButtons.jsx";

export function Toolbar({result, view, onView}) {
    return <Card.Header className="d-flex flex-wrap align-items-center gap-2">
        <ViewButtons views={[VIEWS.fitFit, VIEWS.fullFull, VIEWS.fullNone, VIEWS.fitNone]} view={view}
                     onView={onView}/>
        <div className="flex-grow-1 d-flex flex-wrap align-items-center justify-content-center gap-2">
            <h5 className="mb-0">{result.image}</h5>
            {!result.pending && <>
                <Badge pill bg="secondary-subtle" text="secondary-emphasis">{result.objects.length} objects</Badge>
                <Badge pill bg="secondary-subtle" text="secondary-emphasis">{result.width} x {result.height}</Badge>
                <Badge pill bg="secondary-subtle" text="secondary-emphasis" title="checkpoint">{result.model}</Badge>
            </>}
        </div>
        <ViewButtons views={[VIEWS.fitFit, VIEWS.noneFull]} view={view} onView={onView}/>
    </Card.Header>;
}
