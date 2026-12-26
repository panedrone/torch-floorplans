# 0033. The sheet's size: a cell of a fixed grid, one die

- Status: accepted, implemented (`SHEET_STEP`, `SHEET_ASPECT_MAX`, `SHEET_CELLS` in `tools/training/generator/common/plan.py`, `_CELL`,
  `sheet_cell()`, `cell_frame()` and `sheet_scale()` in `tools/training/generator/common/sheet.py`; micro-scenes
  `tests/test_r27_r28_sheet_grid.py`; spec_simulator_sheet R27, R28 amended 2026-12-16). No data built by
  it yet: the first is v101.16. Supersedes the law of [0028](0028-sheet-size-log-normal-drawn-big.md).
- Date: 2026-12-16

## Context

Two random laws chose the sheet: R27 its shape (square in a third of the plans, else an aspect of 1.2-1.8) and R28
its long side (log-normal by the viewers' galleries, median 1141 px, cut to 320-2048; over 1024 the plan drawn big,
R94). The author on them: the games with probability laws are pulled by the ears; a sheet over 1024 is a risk not
worth taking now.

## Decision

The sheet is a cell of a fixed grid. Both sides go in steps of 256 from 256 to 1024; the two cells of an aspect of
4:1 (256 x 1024 and 1024 x 256) are out. That leaves 14 cells; one die names the cell, every cell alike.

![The grid: width across, height down; the number is what the die names, the cells of 4:1 are out](img/0033-sheet-grid.png)

The cell gives the two things the laws gave: the sheet's aspect (R27: the plan is laid out in a frame of the cell's
aspect, its long side 1024) and its long side (R28: the factor brings the long side of the drawing, turned or not, to
the cell's). Every step after it is as it was: the object limits of R28 may still move the factor, the windows may
still raise it (R86), a turned drawing is turned as before (R91). No cell is over 1024, so no plan is drawn big now;
R94 stays in the code, unused.

Measured 2026-12-16, one upright plan a cell: 10 of the 14 cells give a sheet of exactly their size; the object
limits and the windows' paper raise the small square ones -- 256 x 256 and 512 x 512 to 1024 x 1024, 512 x 768 to
683 x 1024, 768 x 768 to 973 x 973. Of 70 plans as drawn (half turned), 30 on their cell exactly: a turned drawing
keeps the cell's long side, not its aspect.

- 2026-12-16, the author: left so -- the die names the cell, the steps after it keep the right to move the sheet.

## Alternatives rejected

- **The cell first, the drawing fitted to it** (a small cell gets fewer rooms and thicker walls, the sheet never
  moved): it changes the steps, not only the die; not taken (2026-12-16).

- **The log-normal law of 0028 and the aspect law of R27:** two continuous laws tuned by hand, their shares hard to
  see and to argue about; the grid's cells are seen at once and come equally often.
- **A finer grid:** the network needs no exact sheet size; the size of the objects on it already varies by the
  plan's own walls and doors.
- **Keeping the cells of 4:1:** too elongated a sheet for a floor plan (the author, 2026-12-16).
- **Sheets over 1024:** not now; they come back only by a decision of their own.
