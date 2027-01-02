// The same colours as tools/common/plan_io.py COLORS (there BGR, here RGB).
export const CLASS_COLORS = {
    "wall": "#0078ff",
    "window": "#ff00ff",
    "door": "#ffc800",
    "door-s": "#006400",
    "door2": "#ff6a00", // no class of the network now; kept to draw the older checkpoints
    "opening": "#a0522d",
    "open-line": "#00b4b4", // an opening of one dashed line, no class now; kept to draw the older checkpoints
    "door-f": "#a000a0",
    "gap-line": "#a0a000", // the gate's one line across a gap, no class now; kept to draw the older checkpoints
    "fireplace": "#8a2be2", // kept to draw the older predictions
};

// Not given out by the server (tools/common/plan_io.py OFF_CLASSES): left out of the legend.
export const OFF_CLASSES = ["fireplace"];
// Classes the network has no more: in the legend only when the checkpoint shown has found one.
export const GONE_CLASSES = ["door2", "gap-line", "open-line"];

export const CLASSES = Object.keys(CLASS_COLORS).filter((c) => !OFF_CLASSES.includes(c) && !GONE_CLASSES.includes(c));

export function countByClass(objects) {
    const counts = Object.fromEntries(CLASSES.map((c) => [c, 0]));
    for (const o of objects) {
        counts[o.class] = (counts[o.class] || 0) + 1;
    }
    return counts;
}
