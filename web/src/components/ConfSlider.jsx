import React from "react";
import {Button, Form} from "react-bootstrap";

// the confidence from which the polygons are drawn (the author, 2026-12-19): the server gives everything from 0.05
// (backend/config.py LOW), the slider only hides and shows, the plan is not predicted again
export const CONF_MIN = 0.05;
export const CONF_DEFAULT = 0.7; // 0.5 until 2026-12-19, 0.6 until 2026-12-21 (the author)

export function ConfSlider({conf, onConf}) {
    return <div className="d-flex align-items-center gap-2 small" title="the confidence from which objects are drawn">
        <span className="text-body-secondary">confidence</span>
        <Form.Range min={CONF_MIN} max={1} step={0.05} value={conf} style={{width: 120}}
                    onChange={(e) => onConf(Number(e.target.value))}/>
        <span className="font-monospace" style={{width: "2.6em"}}>{conf.toFixed(2)}</span>
        <Button size="sm" variant="outline-secondary" className="py-0 px-1" disabled={conf === CONF_DEFAULT}
                title={`back to ${CONF_DEFAULT}`} onClick={() => onConf(CONF_DEFAULT)}>&#x21BA;</Button>
    </div>;
}
