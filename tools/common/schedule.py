"""
=== panedrone: the training's whole schedule, in one place (the author, 2026-12-26: as in 2024). tools/training/torch/train.py runs
it, the backend shows it in the viewer's status bar (GET /api/stages).

Every stage in its row: the last epoch, the layers trained, the LR before the scale by the batch. Two rows, no slow
end (docs/adr/0015). docs/adr/0015: no 'all' stage (80:4+, 200:all:1e-4 before); docs/adr/0019: the heads alone to
epoch 40 (20 before).
"""

SCHEDULE = "40:heads:1e-3,200:4+:1e-3"  # to 200: the author, 2026-12-30, v223 taken on from e180. The author, 2026-12-29, after v221: "the third stage is useless", two
# stages again, 180 epochs in all (EPOCHS of tools/training/build_run.py; docs/adr/0015). Before:
# "40:heads:1e-3,140:4+:1e-3,180:4+:1e-4" (2026-12-29, v221: the slow end from epoch 140 to 180; started by four
# rows, "...,180:4+:1e-4,200:4+:1e-5", the assistant's reading of his words, and stopped at 180);
# "40:heads:1e-3,160:4+:1e-3,200:4+:1e-4" (2026-12-28, v219
# from e160, v220); "40:heads:1e-3,200:4+:1e-3" (2026-12-26 to 2026-12-28, v206-v219: no LR drop);
# "20:heads:1e-3,120:4+:1e-3" (2026-12-27, v210-v213: 120 epochs of 2000 scenes);
# "40:heads:1e-3,169:4+:1e-3,200:4+:1e-4" before v206


def parse_schedule(s):
    """"20:heads:1e-3,80:4+:1e-3,200:all:1e-4" -> [(last epoch, stage, LR)]"""
    out = []
    for part in s.split(","):
        last, stage, lr = part.split(":")
        out.append((int(last), stage, float(lr)))
    return out


def scaled_schedule(s, epochs, base=None):
    """the schedule stretched to `epochs` (docs/adr/0002): every stage keeps its share of the run; base: the epochs
    the schedule is written for, its last stage's last epoch"""
    base = base or parse_schedule(s)[-1][0]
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
