# Text on the plans

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/text.py`, checked by `tools/evaluate_text.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## Rules

R13. A room name may lie across a bed or a sofa (as "BED 2" on the real plans); it never lies on a wall.

*No crops (R13): not implemented.*

R21. The text of a plan may be in an Eastern script, and it is never a wall, a window or a door (the author,
     2026-12-05: "throw letters of Eastern alphabets into the synthetic set, mere litter is too weak for it").
     Chinese, Japanese (kana with kanji), Korean, Arabic, Hebrew, Devanagari and Thai glyphs pack short strokes,
     little boxes and grids into a word -- the very bits the model outlines as walls -- while the dust of the
     augmentation ([0009](0009-dust-in-augmentation.md)) stands alone and is at most 3 px filled. A plan in such a
     script writes every text in it (room names, notes, dimensions' words), one script per plan, in a face that has
     the script; the words are not translated: each Latin word becomes as many letters of the script as fill about
     the same width (a CJK glyph for every two Latin letters). Unlabelled, as all text. No more text than on any other
     plan: the draughtsman is a sensible engineer who puts the weight on the drawing, not on his verses (the author:
     "we imitate a sensible engineer who stresses the drawing, not his tanka") -- the script replaces the letters of
     the plan's usual names, notes and labels, it adds none.

![rule 21 crops](images/rule_21.png)

*R21, crops of the generator: text on the plans.*

R74. Pale letters across a wall leave it a wall (the author, 2026-12-09, on the pool plan of R44 with `v84` e200: "a
     pseudo-window again, this time in the place of the watermark"; asked to look into it). Measured on the finding
     of R44 (the same plan, the same wall between the bedroom and the living room): the wall is about 40, the
     strokes of the letters cross it from face to face as light bars 2-3 px wide, 68-90 -- lighter by 30-50
     levels. A dark wall with a few light bars across it is what a window with mullions is in the set (R48: a band
     in the wall with lines across it); `v64` broke the wall there, `v84` finds a window. In the set a wall is
     lightened only by the faint fills of R44 (lines at 45 degrees, a grain, a mottle, never bars across the whole
     thickness) and by the watermark of the augmentation ([0008](0008-augmentation-recipe.md) S3: about a tenth of
     the scenes, a big stamp anywhere, so a stroke across a narrow wall is rare; centring it on a wall was measured
     there and did not make it more frequent).
     - In `P_WALL_LETTERS` of the plans `WALL_LETTERS_N` pale words are laid over the drawing, each centred on a
       point of a wall's axis so that its strokes cross that wall and its neighbours: 5-10 Latin letters, the letters
       `WALL_LETTERS_H` wall thicknesses high (12 px at least), strokes 1-3 px, solid or hollow (`WALL_LETTERS_HOLLOW`
       of them), along the wall, across it or at any angle up to 45 degrees.
     - Pale: laid over everything as a light tone (235-255) at the strength `WALL_LETTERS_K` -- a wall of 40 gets
       lighter by about 20-60 levels under a stroke, the paper hardly changes.
     - Unlabelled; the labels do not change: the wall stays a wall under the letters, the windows and the doors stay
       as they are.
     - Not changed: the watermark of the augmentation (0008 S3) and its share; the faint fills of R44.


![rule 74 crops](images/rule_74.png)

*R74, crops of the generator: pale letters across walls. Labels: walls green.*
## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R13 | -- | NOT done |
| R74 | `wall_letters()` in `render()` after R73, before R68, in `P_WALL_LETTERS` of the plans (no random number drawn when off): `WALL_LETTERS_N` words of 5-10 random Latin letters, a Hershey font, the height `WALL_LETTERS_H` x the wall's thickness (12 px at least), drawn on a layer, hollow in `WALL_LETTERS_HOLLOW`, turned along the wall, across it or by up to 45 degrees about a point of a straight wall's axis; blended in as `img (1 - k a) + tone k a`, tone 235-255, k by `WALL_LETTERS_K`; unlabelled | done; no data built by it |

## The recipe

| what | share / value | from |
|---|---|---|
| dimension chains, axis bubbles, leaders | 1.0 (R35; moved from the look-alikes' recipe 2026-12-12) | v29 |
| text | a real font 0.65; slanted 0.35; Cyrillic 0.3 of the plans not in an Eastern script; an Eastern script (R21) 0.25, its seven scripts equally; names over door swings 0.6 | v31; R21 here |
| pale letters across walls (R74) | 0.3 of the plans; 1-2 words; the letters 1.5-4.0 wall thicknesses high; the strength 0.1-0.3; hollow in 0.4 of the words | here |

## The audit

(none)
