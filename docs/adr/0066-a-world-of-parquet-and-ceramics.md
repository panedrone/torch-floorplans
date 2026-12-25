# 0066. A world of parquet and ceramics

- Status: proposed by the author, 2026-12-24; nothing in the code yet. Not settled: the palette of textures (which
  pictures, from where, under what licence), the share of the plans (a third, the author's number, measured against
  nothing yet), how the textures pass R14 and R33, and the build that tries it.
- Date: 2026-12-24

## Context

Today a floor is a tone (R98: rooms each in a tone of their own in half of the plans that are not clean), a grid of
thin lines in the small rooms (`P_TILES`, ADR 0063) or a parquet of hatched cells in some rooms (R33). None of them
looks like the photographed parquet, laminate, tile and stone that the floors of many real drawings carry, whole
rooms and the terrace before the house covered edge to edge, the furniture drawn over them in solid colour.

The author, 2026-12-24: "a world of parquet and ceramics".

## Decision

1. **One plan in three** takes the textured floors: a coin a plan, its own dice.
2. **A palette, a table of textures.** Each room's floor one texture from the table; real pictures of parquet,
   laminate, tile, stone and the like ("lifelike textures from the internet", the author), not drawn by the generator.
3. **Every room**, not a share of them, and **the ground at the house from the street side**, right up to the outer
   walls.
4. **Laid to the edges of the gaps**, as the floors are filled now (R98, 2026-12-22): the texture runs to the walls'
   faces and to the gaps, and every gap is cut out of it after -- the paper's colour in a door, a window, an opening.
5. **Without much fuss** (the author): no fitting of the pattern to the room, no seams at the doors, no borders; the
   texture laid as it comes.
6. **The furniture and the fittings over the floor filled, not outlined**: in these plans every piece covers the
   texture under it with its fill, its outline and inner lines over the fill. R2 (the fill rare, one piece in ten)
   holds for the other plans.
7. **The doors over the texture** (the author, 2026-12-24): the swing's sector not filled, the texture seen through
   it under the arc; a hollow leaf filled, not an outline over the texture (as `hollow_leaf()` fills it now, the
   outline round a solid inside).

## What has to be decided before the code

- **The textures.** Where from and under what licence: the repo is public, so a picture kept in it must allow that
  (public domain or CC0, say). Each picture downloaded with the author's word on it, its source written down beside
  it. How many, and of what kinds.
- **R14.** A floor lighter than every wall by 40 levels: a dark parquet or stone breaks it. Either the texture is
  lightened to the limit or the darker ones stay out of the table.
- **R33.** A parquet of small hatched cells read as pillars by `v50`: a texture with a fine pattern of squares may
  teach the same. To be watched on the real test after the build.
- **What it replaces.** In the plans that take the textures, the tones of R98, the tile grid of `P_TILES` and the
  parquet of R33 are not drawn, or are drawn under the texture: one of the two.
- **The street side.** How far from the house the ground before it reaches, and whether it is the same texture as a
  room's or one of its own (a terrace's tiles, paving).
- **The share.** A third is the author's number; the real drawings have not been counted for it.

## Rejected

Nothing yet.
