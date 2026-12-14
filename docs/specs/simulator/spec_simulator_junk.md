# Chaos: a collage of photographs under the plan

Part of the [specification of the simulator](spec_simulator_principles.md). Since 2026-12-12, by
[ADR 0023](../../adr/0023-junk-instead-of-furniture.md): the chaos mode, switched by the author (`--chaos` of
`tools/build_run.py`, `tools/synth_plans.py`, `tools/draw_scenes.py`; `CHAOS` in `tools/synth/junk.py`). In that mode
the [furniture](spec_simulator_furniture.md) and the [look-alikes](spec_simulator_lookalikes.md) are not drawn (both
were back on 2026-12-13 for `v116` and withdrawn the same day), the collage is; in the ordinary mode none of this page
is drawn. Drawn by `tools/synth/junk.py`; not labelled. The glyphs of symbol and script fonts strewn over the plan
(`v114`-`v116`) are withdrawn (2026-12-13, the author: "why do I need your ideas, the more so without talking them
over. remove your ideas altogether. make only the collages"): they were my idea, not the author's.

## The rules

**What it is.** In the chaos mode, in `P_PHOTO` of the plans (their own dice, `<seed>:<i>:photo`, the plan's stream
untouched) the finished sheet -- turned, resampled, as the network gets it -- is laid over a collage of photographs (the author, 2026-12-13: "by crops I meant collages, assemblies of
different wallpapers; that is where the random came from in my U-Net"): crops of photographs thrown onto
the sheet one over another (the author, 2026-12-13: "a free crop is taken and thrown, turned, straight onto the
canvas; then the next, turned too and got its own way"). A crop is a rectangle of `PHOTO_SIDE` of the sheet's short
side each way, cut from a random photograph of `tools/synth/backgrounds/` (night cities, a forest, a crowd, bark, a
glacier, water; public domain or CC0, credits there), grey, scaled by `PHOTO_ZOOM` (a photograph's pixel to this many
of the sheet; raised to the least that fits), wholly inside the photograph -- never a reflection or a fill past its
edge; `PHOTO_NEG` of the crops are laid as their negative, light for dark (the author, 2026-12-13: "add one more
kind of distortion for the collages -- a negative at random"); it is turned by any angle and laid with its middle on a random pixel of the sheet no crop covers yet, over
what lies there; crops are thrown until no pixel is left uncovered. Its edges lie slanted across the sheet and over
the crops before it: a collage, not a mosaic (2026-12-13: the first collage cut the sheet into upright rectangles,
each filled -- a mosaic, never asked for; before it one photograph lay under the whole sheet, mirrored past its edge
and scaled up to 3: mirrored blots and smears). The plan's lines lie on it in one
intensity of `PHOTO_INK`, black to white: how dark a pixel of the sheet was is how much of it is line, the rest is
the photograph. Every labelled object keeps its own background (the author, 2026-12-12: a window is drawn as its
background first, then its lines, never its lines alone; the same day, the same for every object we label): a wall's
body, a window, a door with its leaf and swing, a sliding door, a folding door, an opening -- its label as drawn, and
its whole opening in the wall -- and so every opening in a wall, an empty gap too: a dark crop
between two wall ends reads as a wall --, from jamb to jamb, from face to face, the niche of a figured gap (R55) included,
whatever its shape on the sheet (a tilted wall, a turned sheet) -- is paper under its lines: taken to the sheet by the
drawing's own resample, every pixel it touches in it, the photograph does not show through it. A dark crop framed by
the wall's ends is a wall's picture, never a window (the windows' spec, How it looks); a hollow wall filled with a
photograph, a door's swing over a night city, are no drawing of a wall or a door either. The photograph shows only in
the rooms, outside the plan and under the unlabelled lines (the text, the floors). The photograph keeps out of `kept()`: the labels and the
openings. The labels do not change. As the hand of the earlier project: the background any crop of the
world, the object changed only in its intensity (ADR 0023, the amendment).

**The details.**

- A plan over a photograph says so in its image entry (`"photo": true`); the audit reads only the others. A plan of the
  chaos mode says `"chaos": true`, the set's info too: the audit reads no furniture, look-alike or R37 check there.
- The photograph is laid after the sheet (R91, R94), with its own dice: a plan of the chaos mode with no photograph
  is the bare plan.

## The recipe

| what | share / value | from |
|---|---|---|
| plans over a photograph | 0.5 | ADR 0023, amended |
| a photograph's zoom | 0.5-1.5, raised to fit (since 2026-12-13) | ADR 0023, amended |
| a crop's side | 0.2-0.8 of the sheet's short side | ADR 0023, amended 2026-12-13 |
| a crop as its negative | 0.5 | the author, 2026-12-13 |

## The audit

None on a built set: the stand holds what is drawn.
