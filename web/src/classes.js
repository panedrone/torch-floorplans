// The same colours as tools/plan_io.py COLORS (there BGR, here RGB).
export const CLASS_COLORS = {
    "wall": "#0078ff",
    "window": "#ff00ff",
    "door": "#ffc800",
    "door-s": "#006400",
    "door2": "#ff6a00",
    "opening": "#a0522d",
    "door-f": "#a000a0",
    "fireplace": "#8a2be2",
};

export const CLASSES = Object.keys(CLASS_COLORS);

export function countByClass(objects) {
    const counts = Object.fromEntries(CLASSES.map((c) => [c, 0]));
    for (const o of objects) {
        counts[o.class] = (counts[o.class] || 0) + 1;
    }
    return counts;
}
