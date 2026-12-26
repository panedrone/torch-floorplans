# 0049. Stairs and tables read as fireplaces

- Status: decided by the author, 2026-12-17: fireplaces off for now -- not generated, not drawn, not recognised; done
  the same day (below). Not closed: the suspects below not measured; the rule for their return not written; the first
  build without them (v101.24) not made; v101.23, already training, still learns them and its checkpoints still
  find them (the server does not give them out).
- Date: 2026-12-17

## Context

v101.23 e110 on two photographed pages of one house (`4.jpeg`, the second floor, and `3.jpeg`, the first floor, both
1936 x 1936):

- `4.jpeg`: the curved stair in the middle of the floor -- its treads fanning round a curved wall -- found as a
  fireplace, a large purple shape over the whole stair; the real fireplace of room 10 at the right outer wall found as
  well.

![v101.23 e110 on 4.jpeg: the curved stair found as a fireplace](img/0049-stairs-fireplace-4-v101.23-e110.webp)

- `3.jpeg`: the dining table of room 7 (a long rectangle with the chairs round it) found as a fireplace, the straight
  stair of the hall as another, a square of the floor of room 2 as a third; the real fireplaces at the left outer wall
  (rooms 4 and 2) found among them.

![v101.23 e110 on 3.jpeg: the dining table and the stair found as fireplaces](img/0049-table-stairs-fireplace-3-v101.23-e110.webp)

A fireplace stands at a wall (spec_simulator_fireplaces); the stair and the table stand in the middle of a room,
away from every wall, and are taken for one all the same.

## Suspects (none measured)

1. **The hearth of tiles.** A fireplace's hearth is a band of tiles in 0.3 of them (`FIRE_HEARTH`), and the label
   follows the silhouette with the hearth: a band of parallel lines inside a `fireplace` label is a stair's treads.
2. **The filled block.** The blocks are filled grey of their own in half the fireplaces (`FIRE_GREY`); a rectangle
   with an outline and a fill inside is a table.
3. **No look-alikes of a fireplace.** Nothing unlabelled that resembles one is drawn on purpose: the stairs (R90)
   and the tables of the furniture are drawn, but whether they come often enough, big enough and away from the walls
   to teach the difference is not known.
4. **The fireplace's place is not learnt.** If the network does not learn that a fireplace stands in a wall or at
   its face, anything of its size and texture anywhere in the room is a fireplace.

## Decision (proposed)

First the measure: how often the generator draws stairs and dining tables, of what size, and whether a fireplace's
hearth of tiles looks like treads at the network's input. Then a rule from it -- stairs and tables drawn as the
unlabelled look-alikes of a fireplace, the hearth's tiles told apart from treads, or a fireplace kept to its wall.
To keep in view with [0045](0045-every-class-shown-evenly.md): more fireplaces shown means more of them found where
there are none, unless their look-alikes come with them.

## Decided, 2026-12-17

The author: fireplaces are, for now, neither generated nor recognised nor drawn. Done the same day:

- the generator places none (`P_FIRE` 0; its dice still thrown, so every other plan keeps its stream) and draws none
  as a piece of furniture either (the fireplace symbol out of `FURN`, `FURN_W`); nothing labelled `fireplace`;
- the class is out of training (`TRAIN_CLASSES` of `tools/training/torch/scenes.py`: six classes again, the sixth model head as
  before 2026-12-15);
- nothing found as a fireplace is given out: `plan_io.OFF_CLASSES` in `tools/inference/predict.py`, `tools/inference/predict_onnx.py`
  and the server's cache key (`backend/`, `tools/serve.py` until 2026-12-26), so the checkpoints that know the class (v101.4 to v101.23) answer
  without it;
- the web viewer's legend leaves it out; the .NET client keeps its index (the server's numbering) for the
  predictions saved before;
- spec_simulator_fireplaces switched off at its head, its rules kept for the return; [0001](0001-classes.md) and
  [0045](0045-every-class-shown-evenly.md) count six classes until then.

A run resumed after an outage on a checkpoint of seven classes (v101.23) needs the fireplace back in
`TRAIN_CLASSES` for that run alone.
