// The same colours as tools/common/plan_io.py COLORS (there BGR, here RGB).
export const CLASS_COLORS = {
    "wall": "#0078ff",
    "window": "#ff00ff",
    "door": "#ffc800",
    "door-s": "#006400",
    "door2": "#ff6a00", // no class of the network from v222 (docs/adr/0101); kept to draw the checkpoints before it
    "opening": "#a0522d",
    "open-line": "#00b4b4", // an opening of one dashed line, a class of v225-v227 alone (docs/adr/0109); kept to draw them
    "door-f": "#a000a0",
    "gap-line": "#a0a000", // the gate's one line across a gap, a class of v223-v227 alone (docs/adr/0109); kept to draw them
    "fireplace": "#8a2be2", // kept to draw the predictions saved before 2026-12-17
};

// Not given out by the server (tools/common/plan_io.py OFF_CLASSES, docs/adr/0049): left out of the legend.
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
