import React, {useEffect, useRef, useState} from "react";
import {Alert, Card, Col, Container, Row} from "react-bootstrap";
import {deleteFromGallery, fetchGallery, fetchWhoIAm, predict, requestLabel} from "./api.js";
import {useAsync} from "./hooks/useAsync.js";
import {useImageUrl} from "./hooks/useImageUrl.js";
import {Header} from "./components/Header.jsx";
import {ErrorBanner} from "./components/ErrorBanner.jsx";
import {Film} from "./components/Wait.jsx";
import {Gallery} from "./components/Gallery.jsx";
import {Stages} from "./components/Stages.jsx";
import {Toolbar} from "./components/Toolbar.jsx";
import {PlanView} from "./components/PlanView.jsx";
import {VIEWS} from "./components/ViewButtons.jsx";
import {BACKDROPS} from "./components/BackdropButtons.jsx";
import {CONF_DEFAULT, CONF_MIN} from "./components/ConfSlider.jsx";

const sameImage = (a, b) => a.gallery === b.gallery && a.file === b.file && a.url === b.url;

const BACKDROP_KEY = "torch-floorplans.backdrop";
const CONF_KEY = "torch-floorplans.conf";
const VIEW_KEY = "torch-floorplans.view";

// the saved view by its name in VIEWS, both fitted at first
function loadView() {
    return VIEWS[localStorage.getItem(VIEW_KEY)] ?? VIEWS.fitFit;
}

// the saved confidence of the slider, CONF_DEFAULT at first
function loadConf() {
    const saved = Number(localStorage.getItem(CONF_KEY) ?? CONF_DEFAULT);
    return saved >= CONF_MIN && saved <= 1 ? saved : CONF_DEFAULT;
}

// the saved opacity when it is one of the buttons, the full drawing otherwise
function loadBackdrop() {
    const saved = Number(localStorage.getItem(BACKDROP_KEY) ?? 1);
    return BACKDROPS.includes(saved) ? saved : 1;
}

export function App() {
    // {gallery: image} | {file: File, save, again} | {url: string, save, again}; again (a time stamp) makes every
    // click of Predict a new request, the same URL or file too
    const [picked, setPicked] = useState(null);
    // the view, kept in the browser between visits as the others
    const [view, setView] = useState(loadView);
    useEffect(() => {
        const name = Object.keys(VIEWS).find((k) => VIEWS[k] === view);
        if (name) {
            localStorage.setItem(VIEW_KEY, name);
        }
    }, [view]);
    // the opacity of the drawing under the polygons, kept in the browser between visits
    const [backdrop, setBackdrop] = useState(loadBackdrop);
    useEffect(() => {
        localStorage.setItem(BACKDROP_KEY, String(backdrop));
    }, [backdrop]);
    const [conf, setConf] = useState(loadConf);
    useEffect(() => {
        localStorage.setItem(CONF_KEY, String(conf));
    }, [conf]);
    const [galleryVersion, setGalleryVersion] = useState(0);
    const [deleteError, setDeleteError] = useState(null);
    // the column of the plans: the wait spinner stands in its middle
    const plansRef = useRef(null);

    const gallery = useAsync(fetchGallery, [galleryVersion]);
    // the first gallery plan is predicted until something else is picked
    const first = gallery.data?.[0];
    const request = picked ?? (first ? {gallery: first.image} : null);
    // every answer carries the request it answers, so an answer is never drawn over another plan's image
    const answer = useAsync(() => request && predict(request).then((data) => ({data, request})),
        [request?.gallery, request?.file, request?.url, request?.save, request?.again]);
    const result = {...answer, data: answer.data?.data ?? null};
    const imageUrl = useImageUrl(request);
    // what is on the screen: the last plan whose answer AND image are both ready. A new request leaves it alone
    // (title, badges, picture, polygons) until its own answer has come and its image has loaded, then the whole
    // view switches at once; a failed request leaves it too, under the error
    const [shown, setShown] = useState(null); // {imageUrl, result, request}
    useEffect(() => {
        if (!request) {
            setShown(null); // nothing to show: the gallery is empty
            return;
        }
        if (!answer.data || !imageUrl || !sameImage(answer.data.request, request)) {
            return;
        }
        let live = true;
        const next = {imageUrl, result: answer.data.data, request: answer.data.request};
        const img = new Image();
        img.onload = img.onerror = () => live && setShown(next);
        img.src = imageUrl;
        return () => {
            live = false;
        };
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [answer.data, imageUrl, !request]);
    // asked again with every plan shown: a server may have moved to a new checkpoint while the plan is a kept answer
    const who = useAsync(fetchWhoIAm, [shown]).data;
    // the wait sign stays up until the view has switched
    const waiting = request && (result.loading || (answer.data && shown?.result !== answer.data.data));
    // the film over the page and the spinner of the header, while anything is on its way
    const busy = gallery.loading ? "Fetching the gallery ..."
        : waiting ? `${requestLabel(request)} → processing ...` : null;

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
        {busy && <Film message={busy} areaRef={plansRef}/>}

        <Container fluid className="vh-100 d-flex flex-column">
            <Row className="flex-grow-1" style={{minHeight: 0}}>
                <Col ref={plansRef} className="h-100 overflow-auto py-2">
                    <Header who={who}
                            onFile={(file, save) => setPicked({file, save, again: Date.now()})}
                            onUrl={(url, save) => setPicked({url, save, again: Date.now()})}/>
                    <ErrorBanner error={deleteError || gallery.error || result.error}/>
                    {saved && <Alert variant="success">Saved to the gallery: <b>{saved}</b></Alert>}
                    {shown && <Card className="shadow-sm">
                        <Toolbar result={shown.result} who={who} view={view} onView={setView}
                                 onAgain={shown.request.gallery ? () => onAgain(shown.request.gallery) : null}
                                 backdrop={backdrop} onBackdrop={setBackdrop} conf={conf} onConf={setConf}/>
                        <PlanView imageUrl={shown.imageUrl} result={shown.result} view={view}
                                  backdrop={backdrop} conf={conf}/>
                    </Card>}
                </Col>
                <Col xs={4} lg={3} className="h-100 overflow-auto py-2">
                    <Gallery plans={gallery.data || []} current={request?.gallery ?? saved}
                             onSelect={(image) => setPicked({gallery: image})} onAgain={onAgain}
                             onDelete={onDelete}/>
                </Col>
            </Row>
            <Row>
                <Stages model={shown?.result?.model}/>
            </Row>
        </Container>
    </>;
}
