import React, {useEffect, useState} from "react";
import {Alert, Card, Col, Container, Row} from "react-bootstrap";
import {deleteFromGallery, fetchGallery, predict, requestLabel} from "./api.js";
import {useAsync} from "./hooks/useAsync.js";
import {useImageUrl} from "./hooks/useImageUrl.js";
import {Header} from "./components/Header.jsx";
import {ErrorBanner} from "./components/ErrorBanner.jsx";
import {Wait} from "./components/Wait.jsx";
import {Gallery} from "./components/Gallery.jsx";
import {Toolbar} from "./components/Toolbar.jsx";
import {PlanView} from "./components/PlanView.jsx";
import {VIEWS} from "./components/ViewButtons.jsx";

const sameImage = (a, b) => a.gallery === b.gallery && a.file === b.file && a.url === b.url;

export function App() {
    const [picked, setPicked] = useState(null); // {gallery: image} | {file: File, save} | {url: string, save}
    const [view, setView] = useState(VIEWS.fitFit);
    const [galleryVersion, setGalleryVersion] = useState(0);
    const [deleteError, setDeleteError] = useState(null);

    const gallery = useAsync(fetchGallery, [galleryVersion]);
    // the first gallery plan is predicted until something else is picked
    const first = gallery.data?.[0];
    const request = picked ?? (first ? {gallery: first.image} : null);
    // every answer carries the request it answers, so an answer is never drawn over another plan's image
    const answer = useAsync(() => request && predict(request).then((data) => ({data, request})),
        [request?.gallery, request?.file, request?.url, request?.save, request?.again]);
    const result = {...answer, data: answer.data?.data ?? null};
    const imageUrl = useImageUrl(request);
    // what is on the screen is always the picked plan: with its answer when there is one (the old one stays while
    // the same plan is predicted again), bare while its first answer is on the way
    const shown = !request || !imageUrl ? null
        : answer.data && sameImage(answer.data.request, request) ? answer.data.data
            : {image: requestLabel(request), objects: [], pending: true};

    // the name the server gave to an image saved into the gallery; the gallery is re-read to show it
    const saved = request?.save && !result.loading && result.data ? result.data.image : null;
    useEffect(() => {
        if (saved) {
            setGalleryVersion((v) => v + 1);
        }
    }, [saved]);

    // a gallery plan through the network once more (the server keeps the answers for gallery plans)
    function onAgain(image) {
        setPicked({gallery: image, again: Date.now()});
    }

    async function onDelete(image) {
        if (!window.confirm(`Delete ${image} from the gallery? The file is removed from the disk.`)) {
            return;
        }
        setDeleteError(null);
        try {
            await deleteFromGallery(image);
        } catch (e) {
            setDeleteError(e);
            return;
        }
        if (request?.gallery === image) {
            setPicked(null); // back to the first plan of the gallery
        }
        setGalleryVersion((v) => v + 1);
    }

    return <>
        {gallery.loading && <Wait message="Fetching the gallery ..."/>}
        {request && result.loading && <Wait message={`${requestLabel(request)} → processing ...`}/>}

        <Container fluid>
            <Row className="vh-100">
                <Col className="h-100 overflow-auto py-2">
                    <Header onFile={(file, save) => setPicked({file, save})}
                            onUrl={(url, save) => setPicked({url, save})}/>
                    <ErrorBanner error={deleteError || gallery.error || result.error}/>
                    {saved && <Alert variant="success">Saved to the gallery: <b>{saved}</b></Alert>}
                    {shown && <Card className="shadow-sm">
                        <Toolbar result={shown} view={view} onView={setView}/>
                        <PlanView imageUrl={imageUrl} result={shown} view={view}/>
                    </Card>}
                </Col>
                <Col xs={4} lg={3} className="h-100 overflow-auto py-2">
                    <Gallery plans={gallery.data || []} current={request?.gallery ?? saved}
                             onSelect={(image) => setPicked({gallery: image})} onAgain={onAgain}
                             onDelete={onDelete}/>
                </Col>
            </Row>
        </Container>
    </>;
}
