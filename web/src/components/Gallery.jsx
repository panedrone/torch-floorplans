import React from "react";
import {Button, Card} from "react-bootstrap";
import {galleryImageUrl} from "../api.js";

export function Gallery({plans, current, onSelect, onAgain, onDelete}) {
    return plans.map((p) =>
        <Card key={p.image} role="button" border={p.image === current ? "primary" : undefined}
              className="mb-2 shadow-sm" onClick={() => onSelect(p.image)}>
            <Card.Header className="small text-break d-flex align-items-start gap-1">
                <span className="flex-grow-1">{p.name}</span>
                <Button variant="link" size="sm" className="p-0 lh-1 text-secondary text-decoration-none"
                        title="Predict again"
                        onClick={(e) => {
                            e.stopPropagation();
                            onAgain(p.image);
                        }}>↻</Button>
                <Button variant="link" size="sm" className="p-0 lh-1 text-secondary text-decoration-none"
                        title="Delete from the gallery"
                        onClick={(e) => {
                            e.stopPropagation();
                            onDelete(p.image);
                        }}>🗑</Button>
            </Card.Header>
            <Card.Body className="p-2">
                <img src={galleryImageUrl(p.image)} alt={p.name} loading="lazy" className="img-fluid"/>
            </Card.Body>
        </Card>
    );
}
