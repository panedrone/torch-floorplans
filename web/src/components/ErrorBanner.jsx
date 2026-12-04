import React, {useState} from "react";
import {Alert} from "react-bootstrap";

export function ErrorBanner({error}) {
    const [dismissed, setDismissed] = useState(null);
    if (!error || error === dismissed) {
        return null;
    }
    return <Alert variant="danger" dismissible onClose={() => setDismissed(error)}>
        <strong>Error:</strong> {error.message || String(error)}
    </Alert>;
}
