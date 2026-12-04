import React, {useState} from "react";
import {Button, Form, InputGroup, Nav, Navbar} from "react-bootstrap";

const IMAGE_TYPES = ".png,.jpg,.jpeg,.bmp,.webp,.tif,.tiff";

function UrlForm({onUrl}) {
    const [url, setUrl] = useState("");
    const value = url.trim();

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
            <Form.Control placeholder="URL of an image to analyze ..." value={url}
                          onChange={(e) => setUrl(e.target.value)}/>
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

export function Header({onFile, onUrl}) {
    return <Navbar bg="body" className="rounded shadow-sm px-3 mb-2 gap-3">
        <Navbar.Brand>Floor-plan predictions</Navbar.Brand>
        <UrlForm onUrl={onUrl}/>
        <FileForm onFile={onFile}/>
        <Nav.Link href="docs" target="_blank" className="fw-bold text-nowrap">API Docs</Nav.Link>
    </Navbar>;
}
