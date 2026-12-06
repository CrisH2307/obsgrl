"""Evidence for two questions about the ObsGRL pipeline, read from runs/obsgrl.

1. Does the generated GRL model contain links, and does the pipeline use it?
2. When stage 1 misses a safety concern, does stage 2 raise it anyway?

Run:  python -m analysis.grl_evidence
"""
import glob
import json
import re

LINK = re.compile(r"->|contributesTo|decomposedBy|dependsOn", re.I)

# Keyword proxies for safety concerns from the NTSB reports (not the judge's matching).
CONCERNS = {
    "uber_2018": {
        "crossing outside a crosswalk": r"crosswalk|mid-?block|jaywalk",
        "operator distraction": r"distract|phone|look(s|ing)? away|inattent|complacen",
        "uncertain detection suppressed": r"reclassif|suppress|discard",
    },
    "williston_2016": {
        "truck crossing the road": r"cross(ing)? (truck|traffic|tractor)|side (profile|of the trailer)|trailer",
    },
    "mountainview_2018": {
        "driver over-reliance": r"over-?rel|complacen|inattent|phone|game",
    },
}


def load_runs():
    for path in sorted(glob.glob("runs/obsgrl/*/*/run_*.json")):
        run = json.load(open(path))
        stages = {s["stage"]: s["parsed"] for s in run["stages"]}
        yield path, run, stages["s1_extract"]["goals"], stages["s2_obstacles"]["obstacles"]


def main():
    runs = list(load_runs())

    print("1. The GRL model")
    no_links = sum(1 for _, run, _, _ in runs if not LINK.search(run["tgrl"]))
    print(f"   runs: {len(runs)}")
    print(f"   TGRL models with no links between goals: {no_links} of {len(runs)}")
    print("   stage 2 input: GOALS (goal list) and CASE only; see src/conditions.py run_obsgrl()")

    print("\n2. Obstacles and goals")
    total = attached = 0
    for _, _, goals, obstacles in runs:
        ids = {g["id"] for g in goals}
        total += len(obstacles)
        attached += sum(o.get("goal_id") in ids for o in obstacles)
    print(f"   obstacles attached to an existing stage 1 goal: {attached} of {total}")
    print("   new goals added by stage 2: 0 (stage 2 has no field for a new goal)")

    print("\n3. Concerns missing from stage 1 goals but raised by stage 2 or 3 (keyword check)")
    for case, concerns in CONCERNS.items():
        case_runs = [r for r in runs if f"/{case}/" in r[0]]
        for name, pattern in concerns.items():
            in_goals = later_only = 0
            for _, run, goals, obstacles in case_runs:
                goal_text = " ".join(g["actor"] + " " + g["text"] for g in goals) + " " + run["tgrl"]
                later_text = " ".join(o["text"] + " " + o.get("violated_premise", "") for o in obstacles)
                later_text += " " + " ".join(i["text"] for i in run["items"])
                hit_goals = bool(re.search(pattern, goal_text, re.I))
                in_goals += hit_goals
                later_only += (not hit_goals) and bool(re.search(pattern, later_text, re.I))
            print(f"   {case:18s} {name:32s} in goals {in_goals}/{len(case_runs)}"
                  f"   raised later, absent from goals {later_only}/{len(case_runs)}")


if __name__ == "__main__":
    main()
