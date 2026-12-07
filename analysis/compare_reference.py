"""Compare the Uber runs with the reference GRL model in docs/uber_reference.tgrl.

For each element of the reference model, count the runs whose output mentions it:
  stage 1  - the goal list and TGRL (B2 and ObsGRL runs)
  later    - ObsGRL obstacles, premises and requirements, when stage 1 did not mention it
  B1       - the requirements from the plain prompt

Matching is by keyword, so read the counts as a guide, not as scores.
Run:  python -m analysis.compare_reference
"""
import glob
import json
import re

# Reference element -> (what it is, ground-truth premise, keyword pattern)
REFERENCE = {
    "AvoidCollisions": ("ADS goal", "", r"avoid\w*\W+(\w+\W+){0,2}collision|collision\W*avoid"),
    "MonitorRoadAndTakeOver": ("operator goal", "", r"(monitor|watch)\w*\W+(the\W+)?road|take\W*over"),
    "DetectOperatorInattention": ("missing goal", "G-U6", r"(detect|monitor|track)\w*\W+(\w+\W+){0,3}(inattent|distract|attention|gaze|eyes)"),
    "DropTrackHistoryOnReclassification": ("decision", "G-U1", r"track\w*\W+history|reclassif"),
    "SuppressBrakingOneSecondNoAlert": ("decision", "G-U2", r"suppress\w*\W+(\w+\W+){0,3}(brak|action|maneuver)|(delay|wait)\w*\W+(\w+\W+){0,3}brak"),
    "VolvoAEBOff": ("decision", "G-U3", r"(aeb|emergency brak\w*)\W+(\w+\W+){0,4}(off|disabl\w*|deactivat\w*)|(disabl\w*|deactivat\w*|turn\w* off|switch\w* off)\W+(\w+\W+){0,4}(aeb|emergency brak)"),
    "OneOperatorMonitorsAndTags": ("decision", "G-U5", r"(single|one|sole|lone)\W+(vehicle\W+|safety\W+|human\W+)?operator"),
    "PedestrianCrossesMidBlock": ("obstacle", "G-U1", r"crosswalk|mid-?block|jaywalk"),
    "OperatorComplacent": ("obstacle", "G-U4", r"complacen|distract|phone|look\w*\W+away|inattent"),
}


def load(condition):
    for path in sorted(glob.glob(f"runs/{condition}/uber_2018/*/run_*.json")):
        run = json.load(open(path))
        stages = {s["stage"]: s["parsed"] for s in run["stages"]}
        yield run, stages


def stage1_text(run, stages):
    goals = stages["s1_extract"]["goals"]
    return " ".join(g["actor"] + " " + g["text"] for g in goals) + " " + run["tgrl"]


def later_text(run, stages):
    obstacles = stages["s2_obstacles"]["obstacles"]
    text = " ".join(o["text"] + " " + o.get("violated_premise", "") for o in obstacles)
    return text + " " + " ".join(i["text"] for i in run["items"])


def split_camel(text):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)


def main():
    b1 = [" ".join(i["text"] for i in run["items"]) for run, _ in load("b1")]
    b2 = [split_camel(stage1_text(run, st)) for run, st in load("b2")]
    obs = [(split_camel(stage1_text(run, st)), later_text(run, st)) for run, st in load("obsgrl")]

    print(f"Uber runs: B1 {len(b1)}, B2 {len(b2)}, ObsGRL {len(obs)}\n")
    print(f"{'reference element':36s} {'kind':14s} {'premise':8s} {'B1':>6s} {'B2 s1':>6s} {'Obs s1':>7s} {'Obs later':>10s}")
    for name, (kind, premise, pattern) in REFERENCE.items():
        hit = lambda text: bool(re.search(pattern, text, re.I))
        b1_n = sum(hit(t) for t in b1)
        b2_n = sum(hit(t) for t in b2)
        s1_n = sum(hit(s1) for s1, _ in obs)
        later_n = sum((not hit(s1)) and hit(later) for s1, later in obs)
        print(f"{name:36s} {kind:14s} {premise:8s} {b1_n:>3d}/{len(b1)} {b2_n:>3d}/{len(b2)} {s1_n:>4d}/{len(obs)} {later_n:>7d}/{len(obs)}")
    print("\nObs later = mentioned by stage 2 or 3 in ObsGRL runs whose stage 1 did not mention it.")


if __name__ == "__main__":
    main()
