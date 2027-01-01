import React, {useEffect, useRef, useState} from "react";
import {Badge, Button, Form, InputGroup, Nav, Navbar} from "react-bootstrap";
import {fetchWhoIAm} from "../api.js";
import {useAsync} from "../hooks/useAsync.js";
import {CheckIcon, CopyIcon, PasteIcon} from "./Icons.jsx";

const IMAGE_TYPES = ".png,.jpg,.jpeg,.bmp,.webp,.tif,.tiff";
const PLACEHOLDER = "URL of an image to analyze ...";

function UrlForm({onUrl}) {
    const [url, setUrl] = useState("");
    const [copied, setCopied] = useState(false); // the copy button shows a tick for a moment
    const [hint, setHint] = useState(PLACEHOLDER);
    const input = useRef(null);
    const value = url.trim();

    // The clipboard API needs a secure context (https or localhost), and a browser may still refuse it: Firefox
    // asks with its own "Paste" pop-up and rejects when that is dismissed, some browsers and settings never allow
    // reading. Then the field takes the focus and says how to paste by hand: no dialog in the way.
    async function paste() {
        try {
            setUrl((await navigator.clipboard.readText()).trim());
            setHint(PLACEHOLDER);
        } catch {
            setUrl("");
            setHint("The browser does not let the page read the clipboard: press Ctrl+V here");
            input.current?.focus();
        }
    }

    // writing is allowed more often than reading; where it is not, the old way: copy the selected field
    async function copy() {
        let ok = false;
        try {
            await navigator.clipboard.writeText(value);
            ok = true;
        } catch {
            input.current?.select();
            ok = document.execCommand("copy");
        }
        if (ok) {
            setCopied(true);
            setTimeout(() => setCopied(false), 1500);
        }
    }

    function saveAndPredict() {
        if (value && confirm(`Save "${value}" to the gallery?`)) {
            onUrl(value, true);
        }
    }

    return <Form className="flex-grow-1" onSubmit={(e) => {
        e.preventDefault();
        value && onUrl(value, false);
    }}>
        <InputGroup size="sm">
            <Form.Control ref={input} placeholder={hint} value={url}
                          onChange={(e) => setUrl(e.target.value)} onBlur={() => setHint(PLACEHOLDER)}/>
            <Button variant="outline-secondary" onClick={paste} title="Paste from the clipboard"
                    aria-label="Paste from the clipboard"><PasteIcon/></Button>
            <Button variant="outline-secondary" onClick={copy} disabled={!value} title="Copy to the clipboard"
                    aria-label="Copy to the clipboard">{copied ? <CheckIcon/> : <CopyIcon/>}</Button>
            <Button type="submit" variant="outline-primary">Predict</Button>
            <Button variant="outline-primary" onClick={saveAndPredict}
                    title="Predict and save the image to the gallery">Predict + save</Button>
        </InputGroup>
    </Form>;
}

function FileForm({onFile}) {
    const [file, setFile] = useState(null);

    function pick(e) {
        const f = e.target.files[0];
        if (f) {
            setFile(f);
            onFile(f, false);
        }
    }

    return <InputGroup size="sm" className="w-auto">
        <Form.Control type="file" accept={IMAGE_TYPES} onChange={pick}/>
        {file && <Button variant="outline-primary" onClick={() => onFile(file, true)}>Save to gallery</Button>}
    </InputGroup>;
}

// the build that answers and what runs it, next to the name: "v238", "PyTorch" or "ONNX". Asked again with another
// checkpoint in the answers (model): a server may have moved to a new one. A file that names no build: its epoch.
// The browser's tab has the runtime's logo and says the build, before the name: a narrow tab shows the start of its title
function WhoIAm({model}) {
    const who = useAsync(fetchWhoIAm, [model]).data;
    const build = who && (who.version ?? `e${who.epoch}`);
    useEffect(() => {
        if (who) {
            document.title = `${build} · torch-floorplans`;
            document.querySelector("link[rel=icon]").href = who.icon;
        }
    }, [build, who]);
    const badge = (background, title) =>
        ({pill: true, bg: "", text: "dark", className: "fw-normal", style: {background}, title});
    return who && <span className="d-inline-flex gap-1 align-items-center">
        <Badge {...badge("#ddd6fe", `${who.model}, epoch ${who.epoch}`)}>{build}</Badge>
        <Badge {...badge("#bfdbfe", `${who.runtime} ${who.runtime_version}`)}>{who.runtime}</Badge>
    </span>;
}

export function Header({model, onFile, onUrl}) {
    return <Navbar bg="body" className="rounded shadow-sm px-3 mb-2 gap-3">
        <Navbar.Brand className="me-0">torch-floorplans</Navbar.Brand>
        <WhoIAm model={model}/>
        <UrlForm onUrl={onUrl}/>
        <FileForm onFile={onFile}/>
        <Nav.Link href="docs" target="_blank" className="fw-bold text-nowrap">API Docs</Nav.Link>
    </Navbar>;
}
