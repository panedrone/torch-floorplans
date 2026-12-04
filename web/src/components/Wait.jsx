import React from "react";
import {Spinner} from "react-bootstrap";

export function Wait({message}) {
    return <div className="position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center
                            justify-content-center z-3">
        <div className="bg-secondary text-white rounded p-3 text-center shadow">
            <Spinner animation="border" className="mb-2"/>
            <p className="mb-0">{message}</p>
        </div>
    </div>;
}
