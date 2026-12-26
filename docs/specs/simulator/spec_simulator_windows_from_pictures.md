# Windows, from the pictures

Written anew on 2026-12-20. The author's word: it rests only on the general descriptions of the window subtypes and on
the pictures of their tables. The rules read back from the code (~~`spec_simulator_windows.md`~~, deleted 2026-12-21 by the author) are not taken
over.

The scope is four types; type 5 brought back on 2026-12-20 and moved into type 1 the same day (its middle a cluster, below). Mush windows, pale windows and the dense windows of thin walls are left out; they will be
decided later, at the level of the table of looks. Every item below has the author's yes.

A window's label runs along the wall from reveal to reveal: the reveal is the wall's end at the gap (the author,
2026-12-20: "from reveal to reveal", not jamb to jamb -- jambs are a door's).

The pictures are in `images/windows/` (~~those of `spec_simulator_windows.md`, "The originals"~~: that spec
deleted 2026-12-21). "Author's crop" marks his own; the other
letters mark crops of unknown choice, kept only by his word.

## The label

One rule for every window of every type (the author, 2026-12-25, ADR 0068); every item below that labels otherwise is
struck by it:

- along the wall, from reveal to reveal (above);
- across, from the window's first line to its last; **the faces drawn across the gap are lines of the window**, so a
  window with lines on both faces is labelled face to face, a sunk band or a cluster with no faces drawn across the gap
  only from its own outer line to its outer line;
- the paper between the lines inside; the sill box and a balcony outside;
- a box wider than a thin wall: face to face of the wall (G63), type 2's face to face of its box (2026-12-21);
- a figured gap (R55): its narrow part, never into the niche;
- one plain rectangle over the whole span, no sections (2026-12-21).

Withdrawn by it: the cluster and the sunk band labelled alone with the faces drawn across the gap outside their label
(2026-12-20); ~~face to face of the wall whatever the lines~~ (ADR 0068's first wording, 2026-12-25, the same day).

## The brush: a profile of a real window

Since 2026-12-25 (the author, ADR 0069; WIN_COLUMNS) every window is drawn by a profile of pixels across a real window,
stretched along the gap from jamb to jamb; the types below decide where a window stands and whether a wall holds one,
their drawing is off and kept as a record. The profiles (tools/training/generator/windows/window_columns.json) are cut across the middle half
of the windows of the real train and val drawings labelled by hand, at the network's input, face to face, and of the
author's two drawings of 2026-12-25; left out: a profile whose middle is darker than its wall's fill, and a profile of
grey fill with lines at the faces only or none (a framed wall from the other side), and a window with no row darker
than 200. With each profile its window's ends at the jambs and joints inside, as pixels (an end no longer than the wall
is thick nor a fifth of the window, a joint no longer than the wall is thick, three at most; none with more than 4 px
darker than 80, none darker than its wall). A plan takes one drawing; each window a window of that drawing of the
nearest thickness at the input, of another drawing when the plan's has none within a quarter of it (1 px at least),
its rows made as many, its ends and joints scaled alike, the middle stretched between them, either face to the street.
No slits: the two ends no more than 0.4 of the gap, every stretch of the middle a thickness long at least, else the
joints go, then the ends. The formulas' sill box, sunk frame and box wider than a thin wall are not drawn. A pair end to end (the author's crop of 2026-12-25: "not one window but two"): of the windows ~~drawn by the brush~~ of either kind of plan, the profiles' and the formulas' (the author, 2026-12-25), the door sill aside,
0.15 two windows end to end in one gap, meeting at 0.35-0.65 of it, in a wall 6 px thick at the input at least and 4
thicknesses long: each three lines one px at the input, the middle one 0.28 of the thickness off a face -- off one face
in the one, off the other in the other, which by a coin --, a black square at each end of each from its middle line to
that face, as long as the wall is thick (a quarter of the window at most), inside the window; each window its own
label, parted where they meet (as one window the two are skew across and pass for a sliding door). Half the plans draw their windows by the profiles, the other half by the types below (a coin a plan, the author, 2026-12-25). A door's
sill (R46) is no window and keeps its drawing as type 2. The label of such a window: from reveal to reveal, face to
face.

## Type 1: the faces and a middle of another make

| crop | what is seen |
|---|---|
| ~~A6~~ | moved to type 3: no plain cluster in its middle (the author, 2026-12-20) |
| ~~A9~~ | moved to type 3: its lines equal, its knots type 3's dots (the author, 2026-12-20) |
| ![R01](images/windows/R01.png) | the faces, a dark bar in the middle; ~~moved to type 3: the bar between the faces no cluster, labelled face to face (the author, 2026-12-21)~~ back in type 1 the same day (the author: "three lines, the middle one bold, back from type 3 to type 1 where it was"), labelled face to face |
| ![R15](images/windows/R15.png) | as R01, back in type 1 (the author, 2026-12-21) |

- The two faces of the wall run across the gap as two thin lines, paper between them (2026-12-20).
- One line in the middle of another make than the faces: ~~a hair line with knots -- at its ends by the reveals (A6)
  or frames along it (A9) --~~ (A6, A9 moved to type 3, 2026-12-20) ~~or a dark bar about a third of the wall thick
  (R01, R15) (2026-12-20)~~ (moved to type 3, 2026-12-21); a dark bar (R01, R15: back from type 3 the same day, the
  author); or a cluster (below, the author, 2026-12-20).
- ~~One label from reveal to reveal and from face to face; the knots inside it (A9) (2026-12-20). The bar and the knots
  only: the cluster labels itself alone (below).~~ ~~The label takes the middle alone, as the cluster: along from reveal
  to reveal, across the bar's thickness ~~or the height of the knots (A9)~~; the faces across the gap and the paper
  between outside it (2026-12-20, the author: "for type 1 only the cluster now"). (2026-12-21: the bar gone to type 3;
  the clusters label themselves as below.) The bar, back in type 1 (2026-12-21): from its first line to its last,
  the faces drawn across the gap -- face to face, the paper between the faces and the bar inside.~~ (The label, 2026-12-25)
- The bar takes small squares on it, in the share of the plans of type 3's squares, centred on it (2026-12-21, the
  author, his crop of a bar with knots along it; kept when the bar came back to type 1). Stand case `t1_bar_sq`.
- **2026-12-21 (the author): "do not draw wall-like middle lines"** -- the bar two of the window's line widths thick
  (`WIN1_BAR`), thicker and darker than the faces, never a wall brush (~~about a third of the wall~~); its squares
  three of its widths (`WIN1_BAR_SQ`): small knots, as on his crop.
- What makes type 1: the mass across the gap gathered as a bell -- a bar, a cluster, a band --, not
  spread evenly or in periods (2026-12-20, the author); the faces across the gap may be drawn or not. A bar
  (~~2026-12-21, the author: "a single line is no cluster", to type 3~~; back the same day). A sunk band of
  three lines and more is type 1 (Type 1, a sunk band, below).

### Type 1, its middle a cluster (type 5 until 2026-12-20)

Moved into type 1 as its third middle (the author, 2026-12-20: "type five moved into type one"; everything decided for
type 5 stays). In the code it keeps the key 5 (`window_type()` 5, the looks t5_k3, t5_k4).


Back from the spec as it stood before the rebuild to the code of v101 (the author's type of 2026-12-11), by his word
of 2026-12-20. Its label: The label (2026-12-25; ~~the cluster alone, as type 3, 2026-12-20~~).

| crop | what is seen |
|---|---|
| ![A20](images/windows/A20.png) | author's crop: a frame with a joint in the middle, much thinner than the wall; ~~one label face to face~~ ~~the cluster labelled~~ The label |
| ![A22](images/windows/A22.png) | author's crop: a box of a line or two in the middle, one section |
| ![A19](images/windows/A19.png) | author's crop: a frame with a joint, a sill box below, a balcony outline; ~~one label face to face~~ ~~the cluster labelled~~ The label |
| ![P234](images/windows/P234.png) | a scan: a close triple in the middle of the wall |
| ![R06](images/windows/R06.png) | a glass pair with frame blocks at the ends |
| ![G24](images/windows/G24.png) | as R06 |
| ![G02](images/windows/G02.png) | a glass pair, frame blocks at the ends, a post in the middle, a balcony; ~~one label face to face~~ ~~the cluster labelled~~ The label |
| ![R23](images/windows/R23.png) | a glass pair with frame boxes at the ends, a sill box out of both faces |
| ![R21](images/windows/R21.png) | a scan: two strips at the outer face, a sill box out of the inner face |
| ~~A17~~ | moved to type 4: a band with a balcony drawn on (the author, 2026-12-20: in type 5 by mistake); since dissolved: Type 1, a sunk band |
| ~~A18~~ | moved to type 4: the window sunk, nothing across at the faces (the author, 2026-12-20); since dissolved: Type 1, a sunk band |
| ~~R03~~, ~~R13~~ | moved to type 4: sunk as A18 (the author, 2026-12-20); since dissolved: Type 1, a sunk band |

- ~~Two or three lines~~ Three or four lines of one make pressed close -- its outline and the glass inside --, with
  their frame blocks, posts and joints, read as one composite thick line; the cluster much thinner than a thick wall
  (2026-12-20, from the type of 2026-12-11; three or four, the author the same day: two lines are no cluster,
  [spec_simulator_harmful](spec_simulator_harmful.md)). Four lines fit walls of 25-28 px alone.
- The faces run across the gap as lines; a sill box off a face or a balcony before it may stand there, outside the
  label (2026-12-20).
- ~~The label takes every line of the window, not the cluster alone: from reveal to reveal and face to face of the wall,
  one label -- no inner sections, the joints and posts inside it (2026-12-20, the author: "not the cluster but all
  the lines"; "then no inner sections").~~ Struck 2026-12-20, the author: a cluster is what type 3 is, close, even
  and plainly one whole; the sill and the faces of the wall are no window and only confuse the training.
- ~~The label takes the cluster alone, as in type 3: along from reveal to reveal, across from the cluster's outer line
  to its outer line. The faces drawn across the gap, the paper between them and the cluster, the sill box and a
  balcony stay outside it. One label, no inner sections, the joints and posts inside it (2026-12-20, the author).~~
  The label (2026-12-25): the faces drawn across the gap are lines of the window, the label face to face.
- ~~A post runs across the whole cluster and cuts it into sections, as a joint of type 3: each section up to the post,
  the post outside the labels; two posts, three sections (2026-12-20, the author: "three sectors, not one").~~
  **2026-12-21 (the author): "the sections inside a span do not work, always label the whole span as one section"** -- one label from reveal to reveal over every joint; a joint drawn like a pier of the wall is not drawn at all ("we pretend not to know of such windows"): nothing inside a span may look like a wall brush. Type 5 draws no posts: an outlined box across the cluster is a pier of a framed wall.

**2026-12-24 (the author): no joints across a window at all** (`P_WIN_JOINTS` 0, ~~0.5~~): "stop drawing these grilles as brushes -- ours is to draw single windows with no fancies; the inference, meeting such a grille in reality, decides whether to label it". Every window of types 3 and 4 one span, no line or ticks across it.
- Not type 4: in type 4 the lines stand apart and nothing runs across the gap at the faces (2026-12-20).
- The cluster stands anywhere between the faces, not bound to the middle (2026-12-20, the author).
- Its frame elements, each at random: frame blocks at its ends by the reveals (R06, G24, G02), outlined or filled;
  ~~posts across it, any number, at equal steps (A20, A19, G02)~~ (not drawn, 2026-12-21); grey glass between its lines (R06, G24, G02)
  (2026-12-20, the author; twenty scenes approved one by one).
- Half of the clusters of a plan made mush, in any wall, black or grey (P_WIN5_MUSH; the author, 2026-12-20: "mush
  always mixed in", the half not from the author); a mush cluster draws no posts (the rule of 2026-12-16, no joint in
  a mush window), its gap lighter than the wall (Spoiling the windows, Mush).

### Type 1, a sunk band (type 4 until 2026-12-20)

~~**Suspended (the author, 2026-12-21):** not drawn at all -- "we pretend we never guessed at such madness"; the network
is not taught these extremes and decides on them by itself (`WIN_SUNK_BAND`).~~ ~~**Drawn again (the author, 2026-12-22):**
left to itself the network read such a window (trehetajnyj, the band in the middle of a 40 px wall, nothing at the
faces) as a sliding door in a vertical wall and as a window in the same picture turned by 90 degrees (`WIN_SUNK_BAND`
on). The rules below as written.~~ **Suspended again (the author, 2026-12-23):** the return of 2026-12-22 was a
crutch; the same plan's sliders are taken to come from the sliding doors cut at the sheet's edge
(spec_simulator_sliding_doors, "Never at the sheet's edge"). `WIN_SUNK_BAND` off, the rules below not drawn.

A band of three lines and more sunk into the gap, nothing across at the faces: the mass gathered as a bell, type 1
(the author, 2026-12-20, type 4 dissolved). In the code it keeps the key 4 (`window_type()` 4, the looks t4_*);
its drawing and label as before. R17, G57 and G60: their lines lie under the old red frame, three read.

| crop | what is seen |
|---|---|
| ![R17](images/windows/R17.png) | a hatched wall, splayed reveals, the band by one face (kept, the author) |
| ![G57](images/windows/G57.png) | as R17 (kept, the author) |
| ![G60](images/windows/G60.png) | as R17 (kept, the author) |
| ![A17](images/windows/A17.png) | author's crop: a band with a post in the middle, a balcony drawn on -- moved from type 5 (the author, 2026-12-20); two sections |
| ![A18](images/windows/A18.png) | author's crop: a band with a post in the middle, sunk -- moved from type 5 (the author, 2026-12-20); two sections, the border in the middle of the double post; across from the band's top line to the line below it, every line of the window inside (its old label left that line out: wrong) |
| ![R03](images/windows/R03.png) | a frame with a double post in the middle, sunk, the wall's ends above and below -- moved from type 5 (the author, 2026-12-20); two sections |
| ![R13](images/windows/R13.png) | as R03 |
| ![A16](images/windows/A16.png) | author's crop: a thin band ~~of two lines~~, small dark frame knots at the reveals and in the middle -- moved from type 2: not two lines (the author, 2026-12-20) |
| ![A12](images/windows/A12.png) | author's crop: a thin band, square frame blocks with rings sunk into the wall ends -- moved from type 2: not two lines (the author, 2026-12-20) |

- The faces stop at the reveals; nothing runs across the gap at the faces' level; the window is a band in the gap,
  sunk (2026-12-20).
- Along the wall the label goes from reveal to reveal; the frame blocks are always inside it (2026-12-20).
- A curved or figured wall end where frame and wall are not told apart: the end sunk deepest towards the window
  is taken for the frame's end, not the wall's; the label goes to it (2026-12-20).
- ~~Across, the label takes the band only, not the empty paper of the gap on either side of it (2026-12-20).~~ The
  label (2026-12-25): with no faces drawn across the gap, the band only; with them, face to face.
- Every line of the window is inside its label; none left out at its edge (2026-12-20, the author on A18).
- No figured sections: every label is a plain rectangle (2026-12-20, the author; for all four types).
- No joints drawn across a sunk band: a post there breaks the pitch, and not one crop of the table shows it -- left
  to the inference to guess should such a drawing come (2026-12-20, the author). A17, A18, R03 and R13 stay as
  pictures of the type; the generator does not draw their posts.

## Type 2: two lines at the faces

**2026-12-22 (the author):** its two lines hairs, the paper between them 15 px at most, as the real ones (The looks
by the wall's thickness); ~~in a wall of any thickness~~ (the same day).

| crop | what is seen |
|---|---|
| ![A10](images/windows/A10.png) | author's crop: a thin black wall; two dark lines at the faces, near-white paper between; short |
| ![A11](images/windows/A11.png) | author's crop: a thin black wall; two grey lines at the faces, light between; long, no joints |
| ![G41](images/windows/G41.png) | a thin tilted wall, two lines at the faces (kept, the author) |
| ![G56](images/windows/G56.png) | as G41 (kept, the author) |

- A thin wall, dark -- not only black (2026-12-20).
- Two lines across the gap, at the faces; no middle, no third line (2026-12-20).
- No grey fill inside the window. The sheet's tone is not trusted: the generator fills the inside itself, white or
  pale -- a pale never as dark as the palest wall the plans may have (2026-12-20, the author: grey inside is avoided;
  on a grey sheet either white or a pale under every wall's tone).
- The lines blurred or crisp, either (2026-12-20).
- In a thin wall the two lines may stand wider than the wall, a box out past both faces alike or past one face alone,
  the other flush; labelled face to face of the box (the author, 2026-12-21; brushes `t2_wide`, `t2_wide1`, stand
  cases of the same names). The box closed by a frame, a line across at each end, in half of such plans (`P_WIN_ENDS`;
  the author, his crop, the same day; stand case `t2_wide_frame`).
- One label from reveal to reveal and from face to face (2026-12-20).
- A sunk band of two lines is type 2 too, in a wall of any thickness, labelled as the band (Type 2, a sunk band of two
  lines, below; the author, 2026-12-20).

### Type 2, a sunk band of two lines (type 4 until 2026-12-20)

~~**Suspended (the author, 2026-12-21):** not drawn at all -- "we pretend we never guessed at such madness"; the network
is not taught these extremes and decides on them by itself (`WIN_SUNK_BAND`).~~ ~~**Drawn again (the author, 2026-12-22):**
left to itself the network read such a window (trehetajnyj, the band in the middle of a 40 px wall, nothing at the
faces) as a sliding door in a vertical wall and as a window in the same picture turned by 90 degrees (`WIN_SUNK_BAND`
on). The rules below as written.~~ **Suspended again (the author, 2026-12-23):** the return of 2026-12-22 was a
crutch; the same plan's sliders are taken to come from the sliding doors cut at the sheet's edge
(spec_simulator_sliding_doors, "Never at the sheet's edge"). `WIN_SUNK_BAND` off, the rules below not drawn.

A band of two lines sunk into the gap, in a wall of any thickness: "two lines go to their brothers in type 2",
whose task is never to look like a wall in a frame (the author, 2026-12-20, type 4 dissolved). Drawn and labelled
as the sunk band of type 1 (above): the label the band only, reveal to reveal.

| crop | what is seen |
|---|---|
| ![A14](images/windows/A14.png) | author's crop: a narrow band by one face of a grey wall, nothing across at the faces |
| ![R36](images/windows/R36.png) | a thin band in the middle of a thick grey wall's gap; its label face to face is wrong: the band only (kept, the author) |
| ![R39](images/windows/R39.png) | as R36 (kept, the author) |

- A band of two lines is filled as type 2: white or a pale under every wall's tone, the sheet's tone not trusted --
  so that it never reads as a wall in a dark frame (2026-12-20).

## Type 3: equal lines face to face

**2026-12-22 (the author): three lines in thin walls too** -- his crop: three hair lines in a wall of 6 px, a pixel of
paper between them. The three symmetric lines stand 2 px apart from line to line in a wall too thin for the usual 3
px off the pixels' grid (as a mush window's), on the grid the middle on a whole pixel, the steps uneven by one (2 and
3 in 6 px) where the paper beside it stays as wide as a line; so walls of 5 and 6 px hold them (~~from 7 px~~).

**2026-12-21 (the author): "in type 3 leave only the three symmetric lines, move the rest to type 4"** -- the clear
three lines had sunk into rare events, lost in type 3's random. Type 3 is now the three equal lines alone: two at the
faces, the third on the axis (`t3_k3`); its joints across and its small squares on the middle line stay with it.
**2026-12-22 (the author):** its lines hairs in a wall of any thickness, the paper between them as wide as the wall
leaves -- the cap of docs/adr/0026 lifted for it (a real one in a thick wall: hairs with wide paper; ours were drawn as
heavy black bars). Every other window keeps the cap.
**2026-12-23 (the author): the step, a second brush of type 3** (`t3_step`, A26, A27) -- always in its frame, the
two faces drawn across the gap; the middle line is no line but a step: one half of the gap a third of the wall from
one face, the other half a third from the other, a small dark square where they meet, a small nub at each jamb
between its half and the face it keeps to (which face the first half keeps to: a coin a plan). The gap is one of two
lengths only, in the plan's one width of a single door (`WIN3_STEP_LEN`, lambdas of it): one door or two; a plan of
this brush has no window of another length. Never in a thick wall: walls up to `WIN3_STEP_T_MAX` 12 px at the input
(the number not the author's: his crops are thin walls, the thick outer walls start at 14 px). Its lines hairs, the
paper as wide as the wall leaves, as the three symmetric lines'; no joints, no small squares, no lines across the ends.
~~Type 3's half of the plans split between its two brushes by the coin.~~ The step is off since 2026-12-25 (the author, ADR 0071: one label over the whole step passes for a sliding door; the construction is two windows, the pair of ADR 0069): type 3 is the three symmetric lines alone.
Everything else below goes to type 4 (next section). ~~Three, four and five lines, the steps at random, the box out of
a thin wall, the inner group, the band with the faces across~~ (moved 2026-12-21).

| crop | what is seen |
|---|---|
| ![A26](images/windows/A26.png) | author's crop (2026-12-23): the step -- a narrow window in its frame, the middle line one half by one face, the other half by the other, a dark square between them, nubs at the jambs |
| ![A27](images/windows/A27.png) | author's crop (2026-12-23): the step in a thin wall of a toilet |
| ![R18](images/windows/R18.png) | three equal lines face to face, cut by lines across the whole width into three sections |
| ![R42](images/windows/R42.png) | as R18, three sections |
| ![G04](images/windows/G04.png) | the plain look: 3-4 equal lines, nothing across (kept, the author) |
| ![G18](images/windows/G18.png) | the plain look (kept, the author) |
| ![G51](images/windows/G51.png) | the plain look (kept, the author) |
| ![A9](images/windows/A9.png) | author's crop: three equal lines face to face, three knots of frames along the middle -- type 3 with its dots; moved from type 1 (the author, 2026-12-20) |
| ~~R01~~ | ~~moved from type 1, labelled face to face (the author, 2026-12-21: "we no longer count a line as a cluster, label from edge to edge, not the centre alone")~~ back in type 1 the same day (the author) |
| ~~R15~~ | ~~as R01~~ back in type 1 (the author, 2026-12-21) |

- ~~The bar (R01, R15) takes type 3's small squares too ... Stand case `t1_bar_sq`. "Do not draw wall-like middle
  lines" ... (2026-12-21)~~ -- the bar back in type 1 the same day, its squares and thickness with it (Type 1).
| ![A6](images/windows/A6.png) | author's crop: three lines face to face, the middle a hair line with small dark knots at its ends; moved from type 1 (the author, 2026-12-20: no plain cluster in its middle) |
| ![G61](images/windows/G61.png) | the plain look (kept, the author) |
| ![R08](images/windows/R08.png) | the plain look, four lines (kept, the author) |
| ![R46](images/windows/R46.png) | the plain look in a grey wall (kept, the author) |
| ![A23](images/windows/A23.png) | author's crop: short end lines at the reveals, one label |
| ![A21](images/windows/A21.png) | author's crop: as A23 |
| ![G20](images/windows/G20.png) | lines across face to face a few px off each reveal, one label (kept, the author) |
| ![R19](images/windows/R19.png) | as G20 (kept, the author) |
| ![A24](images/windows/A24.png) | author's crop: pairs of short ticks across the inner lines in two places -- three sections, their one label wrong |
| ![G26](images/windows/G26.png) | dark frame blocks at the reveals and in the middle with a thin line across -- two sections, its one label wrong |
| ![R24](images/windows/R24.png) | a pale band in a grey wall, ticks across the inner lines in two places -- three sections, its one label wrong |
| ![G63](images/windows/G63.png) | a window box thicker than a thin wall, equal lines inside; its label over the box is wrong: face to face of the wall |
| ![M02](images/windows/M02.png) | author's plan: a sill box off the outer face, past the reveals; its label over the sill past the reveals is wrong |
| ![A25](images/windows/A25.png) | author's crop: wide paper at the faces, the inner lines drawn to the middle -- unequal gaps; one label face to face |
| ![A15](images/windows/A15.png) | author's crop: a scan, ragged lines, two dark joints -- three sections, its one label wrong |
| ![R26](images/windows/R26.png) | a dark block at a reveal, a grey band inside; its label past the faces is wrong: face to face only |
| ![R22](images/windows/R22.png) | a ragged scan, two light bands with a dark line between, no joints (kept, the author) |
| ![R11](images/windows/R11.png) | a wall drawn as an outline, three grey lines in the gap (kept, the author) |

- Three lines and more across the gap, all of one make; the outer ones at the faces; ~~the whole symmetric about the
  wall's axis (2026-12-20)~~. Not type 1: no middle of another make; not type 2: more than two lines.
- **2026-12-21 (the author): "full random of the distances between the inner lines, but no clusters"** -- the steps
  between the lines thrown at random once a plan, each half the even step at least (`WIN3_SPREAD_MIN`), so no two
  lines press together; the lines as wide as the widest step asks (the paper at most `WIN_GAP_MAX` of a line). Where
  the wall is too thin for them, the steps are drawn toward the even one as far as it asks (a line never wider than
  the paper beside it); in the thinnest walls they come even. The wide-paper look (A25) keeps its own steps. Stand
  cases `t3_spread4`, `t3_spread5`.
- One label from reveal to reveal and from face to face~~, but where lines across cut it into sections (2026-12-20)~~.
  **2026-12-21 (the author): "the sections inside a span do not work, always label the whole span as one section"** -- one label from reveal to reveal over every joint; a joint drawn like a pier of the wall is not drawn at all ("we pretend not to know of such windows"): nothing inside a span may look like a wall brush.
- ~~A line across the gap from face to face is the border of the label's sections: each section a label of its own;
  sections in one gap, any number, of any widths (2026-12-20, the author on R18 and R42: their one label over the
  whole gap is wrong).~~ (struck 2026-12-21: the line drawn, inside the one label)
- Lines across at the very reveals are the frame's ends: inside the one label, no border of a section. The frame stays
  plausible -- narrow beside the window, never turning it into a slit (2026-12-20, the author: "not a tank's
  observation slit").
- A joint in the middle of the window -- short ticks across the inner lines (A24, R24), frame blocks with a line
  across (G26) -- ~~is a border of the sections too, each section labelled on its own (2026-12-20, the author)~~ stays
  inside the one label (2026-12-21).
- The sections of one window about equal, none of them a fancy: the pitch kept, as on every crop of the table
  (2026-12-20, the author on random scenes: "not carried away by such asymmetries").
- ~~A pair of ticks is to a section what a gap is to a wall label: each section stops flush against its tick, the ticks
  and the white between them outside every label; a single line across: the border in its middle (2026-12-20, the
  author).~~ (struck 2026-12-21: no sections)
- Small squares on the inner lines, never touching the two outer ones -- a frame's knots, no joint: the sections and
  the label as without them; a px of paper always left white to each outer line, so three tight lines take none;
  their size from a dot three line widths on the middle up to the largest, the small more often; at least 16 px
  apart at the input (2026-12-20, the author's crop; ten scenes of mush taken).
- A section is never wider than the gap in the wall: no label goes past the reveals (2026-12-20, the author on M02, whose
  label took the sill box past the reveals).
- Across, the label goes from face to face of the wall, never past them, even where the window's box is thicker than
  the wall (2026-12-20, the author on G63).

## Type 4: every other window of lines face to face

Since 2026-12-21 (the author), out of type 3: four and five equal lines (`t3_k4`, `t3_k5`), the steps between them at
random; three lines with the middle off the axis at random (`t3_k3_free`); the box out of a thin wall of three, four
or five lines (`t3_k*_wide`); the inner group with wide paper at the faces (`t3_uneven_k2`, `t3_uneven_k3`); the band
with the faces drawn across it (`t4_k*_face_rims`). Drawn and labelled as they were in type 3; the crops are those of
type 3 above. In the code the keys stay (`window_type()` 3 and 4); the author's type of a brush is
`window_brushes.author_type()`.

## The looks by the wall's thickness

Which look is drawn in a wall of which thickness, in px at the network's input. Taken from the code's table
(`tools/training/generator/windows/window_brushes.json`), not from the pictures; accepted for now as a whole (2026-12-20, the author), to be
checked scene by scene, each row kept or changed by his word: all eleven checked and kept (2026-12-20).

**By the size of the picture (the author, 2026-12-23).** On a sheet of 1200 px (1024 at the network's input) the
network took the three far lines of a watermark for a window: the training had drawn such windows on sheets of that
size. Measured on 22 real drawings of 1024-1430 px (161 windows, found by the network at 0.7 and looked at): the widest
paper between two neighbouring lines of a window of three lines and more is 9 px at the network's input (6 in nine of
ten), the thickest wall with a window 19 px; the watermark's lines stood 16-17 px apart, ours on walls of 29-36 px
12 px. Since then, on a picture whose long side at the network's input is 960 px and more (`WINDOW_TABLES`, below), no window
of three lines and more has wider paper between neighbours than 9 px, and no outer wall is thicker than 19 px; a
smaller picture keeps the table as it is (not measured: the real labelled set is all 640 px).

**The window tables (the author, 2026-12-23).** The knowledge of the windows lives in Python, not in the JSON's numbers
alone: `WINDOW_TABLES` is an array indexed by the size of the picture at the network's input (`SIZE_FROM`: its long
side from so many px), each size a table {the wall's thickness at the input: its brush function}. A function owns its
constants, dice and limits and may serve many cells and sizes; what a look draws is checked after it all the same (a
window that does not read is never drawn). The cells now:

- under 960 px, walls 4-46 px: `JSON` -- the row of `tools/training/generator/windows/window_brushes.json`, no limit of its own (the table
  as before; not measured);
- 960 px and more, walls 4-19 px: `P9` -- the JSON's row, the paper between neighbours 9 px at most
  (22 real drawings of 1024-1430 px, 161 windows);
- 960 px and more, walls 20-46 px: `NO` -- no window (the same drawings: no wall with a window over 19 px).

Each new cell is a size or a thickness measured on its own real drawings, with a line here.

**2026-12-22 (the author): types 2 and 3 in thick walls too** -- thrown out of the table for thick walls they were
never drawn there and the network never saw them, while they are frequent. The limits were the code's: two lines only
in walls under 6 px, three lines and type 2 drawn heavy by the cap of docs/adr/0026. Now type 2 stands in a wall of any
thickness and both are hairs with the paper the wall leaves. The upper bound of the table is the thickest real window,
measured on the real labels at the network's input (a picture over 1024 shrunk to 1024; rectangles only, an L, an arc
or a bay overstate it): 46 px (half of the windows 10 px, nine in ten 17, 99 in a hundred 25; 23 of 3171 over 28,
hair lines in thick walls among them). The walls drawn up to the same 46 px (`OBJ_PX`; ~~40~~); the real walls: half
6 px, 99 in a hundred 23, the thickest strips about 34-36, blocks of 40-46 being columns and shafts. ~~The table
up to 28 px~~. The rows below are those of 2026-12-20.

**The paper between the lines, measured (the author, 2026-12-22: "first the thickest window and its wall, then the
thickest wall and its window, for type 2 and type 3 apart; better, the widest paper between a window's lines over all
the drawings").** On the real windows whose profile across shows two or three lines (527 and 683 of 3171), at the
network's input:

- two lines: the paper at most 15 px (99 in a hundred 15, half 3); the thickest window 19 px in a wall of 18; the
  thickest wall 23 px, its window 19, its paper 15 -- white boxes in walls of 16-23 px, never thicker;
- three lines: the paper between neighbours at most 17 px (99 in a hundred 13, half 3); the thickest window 36 px in a
  wall of 35, its papers 7 and 13; among the widest many uneven, two lines by one face and the third apart.

So type 2 stands where its paper is 15 px at most (`WIN2_PAPER_MAX`; hairs: walls up to about 17 px), three lines
where theirs is 17 px at most (`WIN3_PAPER_MAX`; walls up to about 38 px), a random step of three lines drawn toward
the even one until it fits. ~~Type 2 in a wall of any thickness~~ (the same day: a white box of 40 px is no real window).

| look | type | wall, px |
|---|---|---|
| a hair middle with knots of frames along it | 1 | 10-28 |
| two lines at the faces | 2 | 4-5 |
| three equal lines | 3 | 7-28 |
| four equal lines | 3 | 10-28 |
| five equal lines | 3 | 13-28 |
| a box of three lines wider than a thin wall (G63); its label face to face of the wall, not the box (2026-12-20) | 3 | 4-5 |
| a band of two lines by a face | 4 | 11-28 |
| the faces across the gap and a band of two lines by one of them -- type 3 (the author, 2026-12-20) | 3 | 11-16 |
| a band of two lines in the middle | 4 | 10-28 |
| a band of three lines by a face | 4 | 18-28 |
| a band of three lines in the middle | 4 | 18-28 |

~~Every type-4 row: the code labels it face to face with the empty paper of the gap; the rule is the band only (the sunk
band of types 1 and 2, above) -- the code to be brought to it, one fix for all of them (2026-12-20).~~ Every row: The
label (2026-12-25).

~~Not drawn by the code yet, though described above: the dark bar of type 1 (R01, R15) and the knots at the middle
line's ends only (A6).~~ Drawn since 2026-12-20: t1_bar and ~~t1_kends~~, in walls of 10-28 px, as t1_knots (t1_kends out the same day, A6
moved to type 3).

## Spoiling the windows

Not a type: how a window of any look of the tables above is spoiled as real drawings spoil it -- its type, its lines,
their place and its label kept (2026-12-20, the author: Mush and Pale brought back from the old spec as one
instruction for spoiling the windows of the tables; taken without a preview). Two spoilings: mush and pale.

### Mush

**Withdrawn (the author, 2026-12-22): "no forced grey fill in windows at all; mush comes only of thin lines drawn
close, and they are never so pale that drawn close the eye loses the structure; and even dark lines are never drawn so
close that the stripes vanish" -- no window is made mush (`WIN_MUSH_MADE` off, `P_WIN5_MUSH` 0); the lines keep their
step (two px line to line on the pixels' grid, three off it). The rules below are kept as a record.**

- Made, never thrown: a window of type 3 or 5 in a grey wall turns to mush where two of its lines stand WIN_MUSH_TIGHT
  (1 px) of paper apart or closer at the network's input -- the grey lines come so close that they merge
  (2026-12-20, the author; ~~one draw a plan, 0.5 of the plans with grey walls, 0.1 with black walls alone~~).
  ~~In the code so far the clusters of type 5 alone come that close: type 3 keeps two px of paper between its lines
  at least.~~ A grey wall of a plan that takes mush and cannot hold the plain lines of type 3 holds them pressed to
  1 px of paper, the window made mush -- three lines in walls of 5-6 px, four in 7-9, five in 9-12 at the input
  (2026-12-20, the author on his crop of a thin grey wall: "clearly type 3, and no two px there"; ten scenes taken).
- No joint across a mush window: one strip (2026-12-16); its small squares stay, made mush with it.
- Never type 2: no lines between its faces, made grey it reads as a grey wall (2026-12-18).
- One style a drawing: never on crisp walls -- only where the outer walls carry the stripes (grey) (2026-12-18).
- No grey emptiness: its lines, or at least the strip, are told apart by the eye; the lines never under the walls'
  fill (2026-12-16, 2026-12-18).
- Never a dark frame: no sill box, no frame sunk into the wall ends; the window's own frame blocks and posts stay,
  made mush with it (2026-12-16).
- How it is spoiled, as before (the recipe's row "mush windows" of spec_simulator_windows): its strip blurred, the gap
  on average part of the way from its walls' fill to the tone round it, by the degree of the draughtsman's madness,
  one a plan.
- Labelled as its type.

| crop | walls | paper | window | way | details |
|---|---|---|---|---|---|
| ![M01](images/windows/M01.png) | 147 | 255 | 197 | 0.46 | a tilted window, grey framed walls, its lines barely seen (ID_13220) |
| ![M03](images/windows/M03.png) | 113 | 252 | 170 | 0.41 | in a bedroom's side wall: a grey strip 185-205, lines 163-175, no white at all (the 2_png plan, the author's; labelled by its box alone) |
| ![A7](images/windows/A7.png) | 14 | 255 | 180 | 0.69 | moved from type 3 (the author, 2026-12-16): a hair outline, black walls; three equal lines merged into a grey band; two windows on both sides of a filled post, the post a pier of the wall, each labelled from the post's face to its other end; author's crop |
| ![A8](images/windows/A8.png) | 77 | 255 | 190 | 0.63 | moved from type 3 (the author, 2026-12-16): a solid black wall, a blurred scan; blur merges three equal lines into a grey band, labelled face to face; author's crop |
| ![R30](images/windows/R30.png) | 140 | 255 | 204 | 0.55 | moved from type 3 (the author, 2026-12-16): a solid grey wall, 11 px; 4-5 equal lines face to face, two joints across (a single bar and a close pair) |
| ![G50](images/windows/G50.png) | 126 | 255 | 175 | 0.38 | moved from type 3 (the author, 2026-12-16): a solid grey wall, 9 px; the faces and a close inner group, wide paper between them |
| ![A13](images/windows/A13.png) | 160 | 255 | 181 | 0.22 | moved from type 3 (the author, 2026-12-16): a solid grey wall; a band with a frame and two joints (posts), labelled from the sill edge to the outer face; author's crop |
| ![P249](images/windows/P249.png) | 37 | 212 | 179 | 0.81 | moved from type 3 (the author, 2026-12-16): a solid black wall, 7 px, a tiled room -- the paper round the window the room's grey (212); three dense lines face to face, L 13 t |
| ![P253](images/windows/P253.png) | 42 | 220 | 185 | 0.80 | moved from type 3 (the author, 2026-12-16): the drawing of P249, its grey room round the window (220); L 7 t |

### Pale

- A window of any type whose lines are drawn far paler than its wall; only the tone of its lines differs, everything
  else keeps the rules of its type (2026-12-10).
- Whole plans: every window of such a plan pale; their share and depth as before (the recipe's row "pale windows" of
  spec_simulator_windows).
- 2026-12-22 (the author: "the sign of a window is its structure"): a pale window's lines stand 90-120 levels under the
  paper (~~40-80~~), and at the network's input never less than `WIN_LINES_SEEN` = 38 -- the palest of the 47 real
  windows of the test set whose lines are still seen (under it a flat grey band). At 40-80, after the sheet's blur, 53
  of 141 windows fell under it; at 90-120 12 (the plain windows 7).
- Labelled as its type.

| crop | wall | lines | depth | details | label | why pale |
|---|---|---|---|---|---|---|
| ![L01](images/windows/L01.png) | black (darkest 0), 11.2 px | 2, step 4.8 px | 63 | a light band with a darker sash in it | as its type | lines 182 levels paler than the wall's darkest, 63 under the paper |
| ![L02](images/windows/L02.png) | black (darkest 3), 9.6 px | 3, step 3.2 px | 33 | a light band, lines barely seen | as its type | lines 202 levels paler than the wall's darkest, 33 under the paper |
| ![L03](images/windows/L03.png) | grey (darkest 48), 14.4 px | 3, step 4.8 px | 59 | the faces and a pale middle | as its type | lines 132 levels paler than the wall's darkest, 59 under the paper |
| ![L04](images/windows/L04.png) | black (darkest 0), 12.8 px | 3, step 4.4 px | 44 | a light grey band with dark frame blocks | as its type | lines 158 levels paler than the wall's darkest, 44 under the paper |
| ![L05](images/windows/L05.png) | black (darkest 0), 14.4 px | 4, step 3.2 px | 53 | a light band, four lines merged | as its type | lines 202 levels paler than the wall's darkest, 53 under the paper |
| ![L06](images/windows/L06.png) | black (darkest 0), 9.6 px | 3, step 4.0 px | 36 | a light band in a thin black wall | as its type | lines 202 levels paler than the wall's darkest, 36 under the paper |
| ![L07](images/windows/L07.png) | grey (darkest 86), 17.6 px | 4, step 6.4 px | 62 | faces and a middle pair, grey framed wall | as its type | lines 104 levels paler than the wall's darkest, 62 under the paper |
| ![L08](images/windows/L08.png) | black (darkest 1), 9.6 px | 3, step 3.2 px | 65 | three pale lines | as its type | lines 184 levels paler than the wall's darkest, 65 under the paper |
| ![L09](images/windows/L09.png) | black (darkest 4), 9.6 px | 3, step 3.2 px | 18 | a light band, the lines all but gone | as its type | lines 213 levels paler than the wall's darkest, 18 under the paper |
| ![L10](images/windows/L10.png) | grey (darkest 68), 16.0 px | 5, step 3.2 px | 60 | five dense pale lines | as its type | lines 110 levels paler than the wall's darkest, 60 under the paper |
| ![L11](images/windows/L11.png) | grey (darkest 67), 17.6 px | 3, step 6.8 px | 65 | the pale window by the pier the networks call window | as its type | lines 106 levels paler than the wall's darkest, 65 under the paper |
| ![L12](images/windows/L12.png) | grey (darkest 46), 12.8 px | 3, step 4.8 px | 79 | pale lines with knots, grey framed wall | as its type | lines 129 levels paler than the wall's darkest, 79 under the paper |

## The shares

- **Each type a quarter of the plans** (the author, 2026-12-21: "the share of each type 25%"): types 1, 2, 3 and 4 by a
  fair coin, then the brush within the type by a fair coin (`window_brushes.weights()`). ~~**Every brush of the table
  of window looks alike** (the author, 2026-12-21: "we do not play with the shares, we trust the coin stubbornly and to
  the end"): the plan's look is one of the table's brushes (`tools/training/generator/windows/window_brushes.py`) by a
  fair coin, 20 of them -- the bar; two lines, and their box out of a thin wall past both faces or past one face alone;
  three, four and five lines; the inner group with wide paper at the faces,
  two or three lines; the sunk band of two or three lines, by a face or between them, with or without the faces across;
  the cluster of three or four lines; the box out of a thin wall past both faces, of three, four or five lines.~~ (the
  same day) ~~The five types are drawn alike, 0.2 of the plans each (2026-12-20, the author: "every type
  equally, none slighted"). Type 5 moved into type 1 and the exotic types drawn less (the author, 2026-12-20): type 1
  0.15 of the plans -- its bar and knots 0.10, its cluster 0.05 --, type 2 0.3, type 3 0.4, type 4 0.15 (the shares not
  from the author). The sunk band (type 4) dissolved the same day: its 0.15 split by its lines, two to type 2 (about
  0.1), three to type 1 (about 0.05); type 1 0.2, type 2 0.4 in all.~~ (2026-12-20 to 2026-12-21)
- Type 3: small squares on the inner lines in a third of its plans (P_WIN3_SQ), about 1.5-2.5 wall thicknesses
  apart, 16 px at least (WIN3_SQ_STEP, WIN3_SQ_MIN); their size a uniform squared (2026-12-20, a share not from the author: the crops
  show none). A square's side a third of the paper between the outer lines at most, as much white each side as the
  square; no squares where the smallest (three line widths) does not fit (the author, 2026-12-22: squares filling the
  whole window "do not exist"; ~~up to a px short of the outer lines~~).
- Type 3: half of its plans draw joints across the windows (inside the one label, 2026-12-21), one to three a window, the sections about equal (each
  within a tenth of their mean, none shorter than the wall is thick); a line across or a pair of ticks, one kind a
  plan (2026-12-20, 10 random scenes taken by the author one by one).

## The recipe

Moved here word for word from the deleted `spec_simulator_windows.md` (2026-12-21): the numbers the code mirrors.
The types named in its rows are those of the old spec; where they disagree with the sections above, the sections
above rule.

| what | share / value | from |
|---|---|---|
| window types (R45) | type 1, 2, 3, 4, 5 in 0.1, 0.3, 0.4, 0.15, 0.05 of the windows drawn (2026-12-20, the author: type 5, the cluster, moved into type 1 as its middle, and the exotic types, type 1 with its cluster and type 4, drawn less; the shares not from the author; ~~0.2 each~~, the author the same day: every type equally; the changelog keeps the shares before), the plans picked in the same shares and those of type 4 with thick outer walls (provisional, 2026-12-10: the 39 gallery windows the author sorted; that sample was picked for the review, not drawn at random); type 1's middle a bar, a hair line with knots, a dashed line in 1.0, 0.0, 0.0 (the knots out 2026-12-20, A9 moved to type 3, the author; 2026-12-20: the bar back, a third of the wall thick (R01, R15), ~~not drawn since 2026-12-10~~ (the knots had all of type 1); the dashed line out, the author, 2026-12-18; it had half of the plans of type 1), the knots at the ends only in 0.0 of those with knots (~~half, A6~~: A6 moved to type 3, the author, 2026-12-20; along the line, A9), the dashes (none drawn) 0.6 of the thickness long with gaps of 0.3; type 2 only in a wall under the thin limit of the row below, ~~else drawn as type 3~~ (2026-12-16: a thicker wall gets no window); type 3 of 3, 4, 5 lines in 0.56, 0.33, 0.11 (ten, six and two of its originals); type 4 a band of 2 or 3 lines in 0.65, 0.35, its width 0.2-0.6 of the thickness (its originals; was fifteen hundredths to the whole) (never past the room between the faces), pressed to a face in 0.4 of the plans, else anywhere between the faces, and pressed to a face where the faces go on and no frame blocks are drawn (the mirror of type 3 broken), a pressed band 5 px and 0.2 of the thickness wide at least, the faces across the gap in 0.75 of the plans (twenty-two of its thirty originals), lines across the ends in 0.5 of the plans of types 3 and 4, ~~frame blocks at the ends in 0.3, outlined boxes in 0.5 of those~~ (2026-12-18: frame blocks at the ends in 0.0, outlined boxes in 0.5 of those); type 3 with the wide paper at the faces (A25, G50) in 0.07 of ~~its windows~~ its plans (2026-12-16: one look a plan): 2 or 3 inner lines in 0.5, 0.5, the paper at each face 2.0-3.0 of their steps wide, labelled face to face; a type 4 band between drawn faces with its gaps within 1.5 of each other is type 3  (the author, 2026-12-15: the look called type 4 in this row draws a band between the faces drawn across the gap, which is type 3; its plans without the faces across the gap draw type 4, the window sunk into the gap) | the real windows, 2026-12-10 |
| windows wider than their thin wall (R22, G63) | in 0.5 of the plans of type 3 the windows of their thin walls (under the thin limit of the row "windows by the thickness of their wall") are a box 1.5-2.2 of the thickness wide, out past both faces alike, labelled over the whole box | R22, G63, the author, 2026-12-14 |
| windows with ends of their own (R52) | 0.25 of the windows of the outer walls flush with a joint at one end; 0.15 with a balcony door on one side through a post 0.15-0.6 thicknesses | R52 |
| windows sunk into the wall (R66) | type 4: 0.15 of its plans (four of its thirty originals: A12, R24, R36, R39), the frame 0.5-1.0 of the thickness into each wall end, labelled with it | R66, the real windows, 2026-12-10 |
| ~~windows with mullions (R48)~~ | ~~0.5 of the plans (13 of the 24 drawings with long windows): the joints by the length, a section of 4.0-10.0 wall thicknesses drawn per plan, as many joints as the window holds sections less one (none under one and a half sections); a small outlined box across the band in 0.5 of those plans, else two close lines (the filled box: none: withdrawn 2026-12-15, a post)~~ none: withdrawn 2026-12-17 (ADR 0035) | R48, the real windows, 2026-12-10 |
| the paper between a window's lines | 3.0 times its thickest line at most (ADR 0026) | the author, 2026-12-15 |
| mush windows | never type 2 (2026-12-18); never on crisp walls -- only where the outer walls carry the stripes (grey) or the faint pattern (black) (2026-12-18); made, never thrown (2026-12-20, the author): a window of type 3 or 5 in a grey wall whose lines stand 1 px of paper apart or closer at the network's input (spec_simulator_windows_from_pictures, Spoiling the windows), ~~one draw a plan after its walls: in half of the plans with grey or grey-framed walls among their walls, in a tenth of those with black walls alone (A7, A8); mush or not, every window of the plan alike,~~ each reckoned from its own wall (the grey's fill, the black's ink): the window drawn as its type, then made over by the degree of the draughtsman's madness, one a plan from 0 (light, M02) to 1 (heavy, M03), the light more often (a uniform squared: half the plans under 0.25) -- its strip blurred 0.3-1.2 px at the network's input (a third of the step of its lines at most) so that no edge stays sharp and the stripes stay, its lines ~~90-20 levels under the paper between them after the blur, by black walls 90 whatever the degree~~ 90 levels under the paper between them after the blur by any wall, whatever the degree, a wall too light for it (paper under 110 over its fill) drawing no mush (the author, 2026-12-18: two crops of pale strips with nothing seen in them on light grey walls) (M02: 115-156 on 160-230; M03: 163-175 on 185-205): some stripes always told apart by the eye, its lines never under the walls' fill; never a dark frame: no sill box, no frame sunk into the wall ends, nothing drawn past its gap and label, a band thicker than its wall made mush whole with its outline; one strip: no joint across the whole gap (a pier of the wall, the window read as two -- the author, 2026-12-16); the parts of the window itself stay, made mush with it: the frame blocks at its ends and the joints inside a band narrower than the wall (R30, A13), the gap 0.2-0.85 of the way from its walls' fill to the tone round it on average (0.6-0.85 by black walls), the tone round it the median of a ring of 4 px round its gap and label in the sheet before it, the wall left out (20 levels over its fill at least): the paper, or a toned floor; labelled as its type | the author, 2026-12-16; M01-M03; the first try (sharp lines in the walls' fill on a grey gap, no blur) withdrawn the same day: "no mush in it" |
| window lines against their wall and paper (R78-R83) | a window only in a wall 4.0 px thick at least; the lines 95.0 levels under the paper of the gap at least (~~120~~, the author, 2026-12-24: a line of 160 well seen on white; as drawn, deep enough that the dark windows are seen as the real ones); the gap 1.0 thickness of its own wall long at least, a square (ADR 0067; ~~2~~); ~~mullion sections 1.5 thicknesses at least (and 6 px), a mullion box at most 0.25 of its section~~ (withdrawn 2026-12-17, ADR 0035); the lines 2 hair widths apart; ~~the paper of the resample counted less 1.5 px of antialiasing at each side of a line;~~ (2026-12-16: no resample is measured, the lines are reckoned) a hair 0.9 px at the network's input at least (of the sheet until 2026-12-10) | R78-R83 |
| window lengths (R84) | the author, 2026-12-24: from 1.0 thickness of its own wall (a square) to the most for that thickness, even between, no table of shares; the most, the 95th percentile of the 3216 real windows, by the wall's px at the network's input: 5.0 px 23.4, 7.0 px 18.4, 9.0 px 13.1, 11.5 px 12.1, 15.0 px 8.7, 19.5 px 6.9, 30.0 px 5.1 thicknesses, straight between (`WIN_MAX_T`, ADR 0067). ~~the small windows and those by a pier: thicknesses of the wall by the real deciles 2.0, 2.4, 3.1, 3.7, 4.2, 4.7, 5.3, 5.9, 8.0, 10.0, 20.0~~ | here |
| rows of small windows (R86) | 0.4 of the windows followed by a pier go on to a row of 3 or 4 windows | here |
| type 1's middle bar and knots (R75) | ~~the bar 0.25-0.4 of the thickness (R01, R15; was up to a third), its middle within 0.15 of it off the axis, on walls of 10 px and more (thinner: the dashed middle);~~ (2026-12-16: the bar is not drawn, its numbers are out of the code; the knotted line in walls of 10 px and more at the network's input, a thinner wall gets no window) the knots on a hair line, equal sections of 1.5-2.5 wall thicknesses (A9: four sections of about that, three knots; was up to eight, one knot in most windows) | R75, the real windows |
| long windows (R76) | none: withdrawn 2026-12-10 (was a quarter of the plans), its last constant removed in v101.5 | here |
| balconies (R47) | 0.3 of the plans: 0.5 of the windows and doors of their outer walls, a cross in 0.5 of the balconies, a double outline in 0.5; unlabelled; open at the wall, out of a window too (the author, 2026-12-18: its side along the face lay on the window's outer line in the full ink, a black stick by a pale window) | R47 |
| thin lines at the edge of a gap (R56) | 0.35 of the plans: a loggia in 1-2 outer walls 7 px (x PX) thick or more, 0.4-0.9 of the longest free run; 0.3 of the other empty gaps of such walls; the edge on one face: a stick of 1-3 hair lines, unlabelled, or in 0.35 a solid stroke 0.25-0.5 of the thickness (4 px at least), labelled wall | R56 |
| the lines a wall's windows take | the plan's look ("One look a plan", 1), none given up or added: a wall under 6.0 px at the network's input takes the two-line windows of type 2 alone, the other looks where their lines stand 2.0 px apart there at least on its pixels, 3.0 on no grid of pixels (2026-12-17; ~~the same everywhere~~ 2026-12-16); ~~edges counted, by the wall's thickness at the network's input: from 0.0, 6.0, 10.0, 13.0 px a third line and a fourth or more in 0.19 and 0.0, 0.66 and 0.14, 0.86 and 0.31, 0.9 and 0.43 of the walls; the third line is dealt (two lines on the rest) (2026-12-16: the lines are the plan's look, two only in a thin wall: "One look a plan"), the fourth is not: type 3's 3, 4 or 5 equal lines and type 4's band and faces, up to five lines, are their looks', the step of the dense windows permitting (the author, 2026-12-10: type 3 comes in four and five lines, type 4 in five; dealt as a cap over the looks, the fourth line was 1-3% of the windows against the real 14-43%, type 4 gave up its faces or fell to two flush lines) (the wall's own dice; the real windows by the width of their label, 2026-12-10: the monolith's shares, a third line from 6 px and a fourth only from 13 px, left the thin walls two-line boxes); a pale window (the row of pale windows below) is not capped~~ | the monolith's rule, back 2026-12-10 (the author: the lines as they were); the shares measured on the real windows 2026-12-10 (dense windows by the originals) |
| windows by the thickness of their wall | in walls under 6.0 px 0.08 of the windows placed are kept; the lines 2.0 px from line to line at the network's input at least where they stand on its pixels (a white pixel between, as the stand draws them), 3.0 where they stand on no grid of pixels (a sheet drawn at a scale off the input's pixels) -- two px of paper between hair lines smeared over two pixels each, white as in every picture of this spec; a mush window as on the pixels, grey through by its own rule (M02), every window, pale ones too (the author, 2026-12-17: "not one picture of the spec has such black windows"; at ~~2.0~~ off the grid the one px of paper was greyed to 145 by the lines, the window a dark bar; the real dense windows had the 10th percentile of the step at 2 px in labels under 10 px, the median 3: 2026-12-10, the originals D01-D10); ~~the legs of a bay and the thick windows (R72, R75) keep 1.75 px of paper between their lines and 1.5 of antialiasing at each side~~ (2026-12-16: every line keeps the same measures, "One look a plan", 2) | the real windows, 2026-12-09, 2026-12-10 |
| the background of a window | the sheet's paper, 255.0 levels, from face to face, whatever the lines | R83 |
| the windows' lines against their wall (R78) | one tone a plan whatever the wall, of six alike by the coin: 0.0, 32.0, 64.0, 96.0, 128.0, 160.0 -- 160 the lightest a window's line may be, a step of 32 (the author, 2026-12-24: "160 is well seen on white"; ~~0, 60, 120~~); only the tones darker than the darkest floor (`FLOOR_TONE`'s least, 185: none dropped today), so that a window's line never melts into a room's floor (the author, the same day); a hair line thinner than a px at the network's input darker, seen 38 under the paper there at least; ~~one of ten offsets a plan over the darkest of the wall, the deciles of the 372 real plans less the thin line's own loss: on solid walls 20 darker, then 0, 25, 40, 55, 65, 75, 95, 115, 145 lighter; on grey walls 30 and 10 darker, then 10, 25, 45, 55, 70, 75, 90, 105 lighter~~ | the author, 2026-12-24 (~~the real plans, 2026-12-10~~) |
| pale windows | 0.0 of the plans (the author, 2026-12-24: the window lines one of six tones, 160 the lightest, R78; ~~0.15~~), ~~0.15~~ of the plans (fewer than the real, 59 of the 253 real plans with windows of lines: the author, 2026-12-15, "fewer pale plans" -- they come by whole plans and one plan swings a set past the audit of the windows paler than nature); ~~in such a plan a share of its windows picked from 0.12, 0.17, 0.36, 0.81, 1.0 (the real quartiles: most pale plans mix pale and dark windows), the wall's own dice;~~ (2026-12-16: every window of such a plan pale, "One look a plan", 1); any type and any count of lines, two included (a third of the real ones); the lines 90.0-120.0 levels under the paper of the gap as drawn (~~40-80, seen at the network's input a median of 52-58, the real 54~~; the author, 2026-12-22: the structure seen, 38 at least at the input), their step as every window's (the row of windows by the thickness of their wall) -- a light band with its lines barely seen is a pale window, as the originals L02, L05, L09 | the real windows, 2026-12-10 (The originals: pale windows) |
| a sill off a face (R45) | type 4: 0.2 of its plans with the faces drawn (six of its thirty originals: A17, A19, R23, R21, G02, A14), a box of hair lines off the face into the room, never to the street (the author, 2026-12-18; was: off the face the band stands at), 0.2-0.6 of the thickness deep, past the jambs by up to 0.3 of the thickness a side; labelled with its window (since 2026-12-15) | R45, the real windows, 2026-12-10 |
| a small picture blown up (R20) | 0.0 of the plans (withdrawn by R59; was a quarter) | R59 |
| ~~bay windows (R72)~~ | withdrawn by the author, 2026-12-17; ~~0.4 of the plans (back 2026-12-15; off since 2026-12-10); 0.3 of the windows of their straight outer walls, one at least, 0.04 of the frame long or longer; the legs 0.25-0.6 of the gap length deep; a V, a trapezoid, an arc of 5-7 legs 0.4 / 0.3 / 0.3; only where the bay's box meets no other wall~~ | here |
| windows through posts | 0.4 of the windows followed by a pier go on as a row through posts instead: 2-4 windows of one length, the posts 0.4-1.2 thicknesses long, 4.0 px at least (half that until 2026-12-15: unseen in a thin wall, three labels on what read as one pale window); each window labelled to its jamb, the posts wall | windows through posts, 2026-12-15 |
| a line along the outer face; piers between windows (R69) | 0.3 of the plans, 1-2 outer walls with two windows or more, 1-2 hair lines 2-5 hair widths off the face; a pier after 0.5 of the windows, 0.5-3.0 thicknesses long | here |
