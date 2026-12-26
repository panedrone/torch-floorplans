"""
=== panedrone: the training's whole schedule, in one place (the author, 2026-12-26: as in 2024). tools/training/torch/train.py runs
it, the backend shows it in the viewer's status bar (GET /api/stages).

Every stage in its row: the last epoch, the layers trained, the LR before the scale by the batch. The LR x0.1 from
epoch 170 was a separate --lr-drop-epoch elsewhere until 2026-12-26: a third stage nobody saw. docs/adr/0015: no
'all' stage (80:4+, 200:all:1e-4 before); docs/adr/0019: the heads alone to epoch 40 (20 before).
"""

SCHEDULE = "40:heads:1e-3,200:4+:1e-3"  # the author, 2026-12-26: as v206 continued from e160 without the LR drop
# (docs/adr/0015); "40:heads:1e-3,169:4+:1e-3,200:4+:1e-4" before, the LR x0.1 from epoch 170


def parse_schedule(s):
    """"20:heads:1e-3,80:4+:1e-3,200:all:1e-4" -> [(last epoch, stage, LR)]"""
    out = []
    for part in s.split(","):
        last, stage, lr = part.split(":")
        out.append((int(last), stage, float(lr)))
    return out


def scaled_schedule(s, epochs, base=200):
    """the schedule stretched to `epochs` (docs/adr/0002): every stage keeps its share of the run"""
    return ",".join(f"{round(last * epochs / base)}:{stage}:{lr}" for last, stage, lr in
                    ((int(x), y, z) for x, y, z in (p.split(":") for p in s.split(","))))


def stage_of(schedule, epoch):
    for last, stage, lr in schedule:
        if epoch <= last:
            return stage, lr
    return schedule[-1][1], schedule[-1][2]


def stages(s=SCHEDULE):
    """the schedule as the viewer shows it: [{first, last, stage, lr}]"""
    out, first = [], 1
    for last, stage, lr in parse_schedule(s):
        out.append({"first": first, "last": last, "stage": stage, "lr": lr})
        first = last + 1
    return out
