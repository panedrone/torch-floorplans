"""
=== panedrone: the training's whole schedule, in one place. tools/training/torch/train.py runs
it, the backend shows it in the viewer's status bar (GET /api/stages).

Every stage in its row: the last epoch, the layers trained, the LR before the scale by the batch. Two rows, no slow
end, no 'all' stage; the heads alone to epoch 40.
"""

SCHEDULE = "40:heads:1e-3,200:4+:1e-3"  # 200 epochs in all (EPOCHS of tools/training/build_run.py)


def parse_schedule(s):
    """"20:heads:1e-3,80:4+:1e-3,200:all:1e-4" -> [(last epoch, stage, LR)]"""
    out = []
    for part in s.split(","):
        last, stage, lr = part.split(":")
        out.append((int(last), stage, float(lr)))
    return out


def scaled_schedule(s, epochs, base=None):
    """the schedule stretched to `epochs`: every stage keeps its share of the run; base: the epochs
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
