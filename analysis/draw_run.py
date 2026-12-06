"""Draw the goal model one ObsGRL run produced: actors, goals, and the obstacles stage 2 attached.

Prints Graphviz DOT. Needs Graphviz installed to render:
  python -m analysis.draw_run runs/obsgrl/uber_2018/gpt-6-luna/run_1.json | dot -Tpng -o model.png
"""
import json
import sys
import textwrap
from collections import defaultdict


def wrap(text, width):
    return "\\n".join(textwrap.wrap(text.rstrip("."), width))


def short(text, words=9):
    parts = text.split()
    return " ".join(parts[:words]) + (" ..." if len(parts) > words else "")


def to_dot(run):
    stages = {s["stage"]: s["parsed"] for s in run["stages"]}
    goals = stages["s1_extract"]["goals"]
    obstacles = stages["s2_obstacles"]["obstacles"]
    attacked = {o["goal_id"] for o in obstacles}

    by_actor = defaultdict(list)
    for g in goals:
        by_actor[g["actor"]].append(g)

    lines = ['digraph G { rankdir=LR; nodesep=0.15; ranksep=0.5; fontname="Helvetica";',
             'node [fontname="Helvetica", fontsize=10]; edge [fontname="Helvetica", fontsize=9];']
    for i, (actor, actor_goals) in enumerate(by_actor.items()):
        lines.append(f'subgraph cluster_{i} {{ label="{actor}"; style="rounded,dashed"; color="#555555";')
        for g in actor_goals:
            fill = "#fde2e2" if g["id"] in attacked else "white"
            lines.append(f'{g["id"]} [label="{g["id"]}: {wrap(g["text"], 28)}", shape=box, '
                         f'style="rounded,filled", fillcolor="{fill}"];')
        lines.append("}")
    for o in obstacles:
        label = f'{o["id"]} ({o.get("guide_word", "")}): {wrap(short(o["text"]), 30)}'
        lines.append(f'{o["id"]} [label="{label}", shape=parallelogram, style=filled, '
                     f'fillcolor="#c0392b", fontcolor=white];')
        lines.append(f'{o["id"]} -> {o["goal_id"]} [color="#c0392b", style=dashed, label="obstructs"];')
    lines.append("}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(to_dot(json.load(open(sys.argv[1]))))
