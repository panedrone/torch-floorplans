import React from "react";

// small line icons drawn here (no icon package): 16 x 16, in the colour of the text around them

function Icon({children}) {
    return <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.3"
                strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" style={{verticalAlign: "-0.2em"}}>
        {children}
    </svg>;
}

// a clipboard with an arrow out of it: paste from the clipboard
export function PasteIcon() {
    return <Icon>
        <path d="M5.5 2.5h-2a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h9a1 1 0 0 0 1-1v-10a1 1 0 0 0-1-1h-2"/>
        <rect x="5.5" y="1.2" width="5" height="2.6" rx="0.8"/>
        <path d="M8 6.5v5M5.9 9.4 8 11.5l2.1-2.1"/>
    </Icon>;
}

// two sheets: copy to the clipboard
export function CopyIcon() {
    return <Icon>
        <rect x="5.5" y="5.5" width="8.5" height="9" rx="1.2"/>
        <path d="M10.5 3.5v-1a1 1 0 0 0-1-1h-6.5a1 1 0 0 0-1 1v7.5a1 1 0 0 0 1 1h1"/>
    </Icon>;
}

// a tick: done
export function CheckIcon() {
    return <Icon>
        <path d="M3 8.5l3 3 7-7"/>
    </Icon>;
}
