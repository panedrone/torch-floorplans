import {useEffect, useState} from "react";

// {data, error, loading} of an async call; re-runs when deps change, drops answers of stale calls
export function useAsync(fn, deps) {
    const [state, setState] = useState({data: null, error: null, loading: true});
    useEffect(() => {
        let live = true;
        setState((s) => ({...s, error: null, loading: true}));
        Promise.resolve()
            .then(fn)
            .then((data) => live && setState({data, error: null, loading: false}))
            .catch((error) => live && setState({data: null, error, loading: false}));
        return () => {
            live = false;
        };
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, deps);
    return state;
}
