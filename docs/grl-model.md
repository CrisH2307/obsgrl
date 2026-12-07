# The Uber case as a GRL model

ObsGRL v1 asks the model for a goal model in TGRL, but what comes back is a list of goals grouped by actor. This page shows that output next to a reference GRL model of the same case derived from the NTSB report, and explains what the gap means for the method.

## What v1 extracts

![Goal model from ObsGRL run 1, Uber, GPT-6 Luna](figures/v1-uber-luna-run1.png)

Run 1 on the Uber case with GPT-6 Luna: 12 actors, 22 goals, 10 obstacles. Goals that an obstacle attacks are shaded. There are no AND/OR refinements, no softgoals and no contribution links. This is typical: `analysis/grl_evidence.py` finds no links between goals in 29 of the 30 ObsGRL runs. Stage 2 never reads the TGRL anyway. It receives the flat goal list and the case text (`run_obsgrl` in `src/conditions.py`).

Redraw any run with `python -m analysis.draw_run <run file> | dot -Tpng -o model.png`.

## Reference model

![Reference GRL model of the Uber ATG case](figures/uber-reference-grl.png)

Derived from NTSB HAR-19/03 as a reference for what stage 1 should produce. It is not the output of any run. Editable version: [Lucidchart](https://lucid.app/lucidchart/ccc77e31-e4ae-45f4-9416-2a269d09f0db/view).

| Element | Drawn as | Meaning |
| --- | --- | --- |
| Goal | oval | achieved or not, such as "Avoid collisions" |
| AND / OR refinement | arrow from child to parent | AND needs every child; OR needs one, so the children are alternatives |
| Chosen alternative | orange oval | the option ATG picked at an OR, a design decision |
| Rejected alternative | grey dashed oval | the option it did not pick; most were adopted after the crash (pp. 30, 41) |
| Softgoal | cloud | a quality with no sharp yes or no, such as "Pedestrian safety" |
| Contribution | green + / red - | a choice helps or hurts a softgoal |
| Obstacle | red parallelogram | a condition that blocks a goal (KAOS obstacle analysis, not GRL) |
| Missing goal | red dashed oval | a goal the system needed and did not have |
| `[G-Ux]` | tag | the matching premise in `ground_truth/uber_2018.json` |

The same model is in text form in [`uber_reference.tgrl`](uber_reference.tgrl), written in the TGRL style that stage 1 is asked to produce. It passes the same check as the run outputs (`src/tgrl.py`) and has 19 links, where 29 of the 30 ObsGRL runs have none. Contributions use `help` and `hurt`; obstacles are kept as comments because they are not GRL elements.

### The four design decisions

| OR goal | ATG chose | Rejected | Helps | Hurts | NTSB | Premise |
| --- | --- | --- | --- | --- | --- | --- |
| Track objects over time | drop track history when the class changes | keep the history | no reason given | accurate path prediction | pp. 17, 39, 41 | G-U1 |
| Respond to emergencies | suppress braking for 1 s, no operator alert | brake at once, even only to mitigate | few false alarms | timely braking | pp. 13, 30, 40 | G-U2 |
| Keep a backup collision layer | ADS only, Volvo AEB off | keep Volvo AEB on | no radar interference | backup safety layer | pp. 22, 40, 41 | G-U3 |
| Monitor the road and take over | one operator monitors and tags | two operators | more test vehicles | operator attention | p. 29 | G-U5 |

The "helps" column states the reasons the report gives (radar interference on p. 40, fleet size on p. 29, aborting severe maneuvers on p. 40). Turning those reasons into softgoals and contribution links is our modelling, not the report's.

### What the model shows

Five of the six Uber premises sit on a decision or on a missing goal, not on a goal the system already had:

- G-U2, G-U3 and G-U5 are chosen alternatives that hurt safety.
- G-U1 is a decision (drop track history) plus an obstacle (a pedestrian crossing mid-block, with no jaywalking goal in the system, p. 39).
- G-U6, catching operator inattention as it happens, is a goal the system did not have.
- Only G-U4, operator complacency, is a plain obstacle on an existing goal.

A flat goal list has nowhere to put a decision or the trade-off behind it. That matches the B2 result: goal extraction alone recovered 7% of the premises.

## Can stage 2 recover what stage 1 missed?

Partly. Stage 2 sees the case text, so it raises concerns that stage 1 never turned into goals. From `analysis/grl_evidence.py`, over 10 ObsGRL runs per case:

| Concern | In stage 1 goals | Raised only later |
| --- | --- | --- |
| Uber: operator distraction | 0 / 10 | 8 / 10 |
| Uber: crossing outside a crosswalk | 1 / 10 | 7 / 10 |
| Williston: truck crossing the road | 0 / 10 | 8 / 10 |

It cannot add the missing goal itself. All 300 obstacles attach to a goal that already exists, because the stage 2 output has no field for a new one. So a missed concern comes back only as an obstacle on a nearby goal. In the run drawn above there is no "avoid collision" goal for the driving system, so the mid-block pedestrian obstacle (o10) attached to the Pedestrian's goal instead. These counts use keywords, not the premise matching used for recall.

## What v2 changes

1. Stage 1 returns a real GRL model: goals, softgoals, AND/OR refinements, the chosen alternative at each OR, and contribution links.
2. Stage 2 analyses obstacles on goals and on each chosen alternative: what did picking it assume, and what breaks if that is false?
3. Stage 2 can propose a missing goal.
4. Case descriptions state design decisions as plain facts ("Volvo AEB is off in autonomous mode") without saying they failed.
5. v2 is scored against the same ground truth, so v1 and v2 compare directly.

v2 is not implemented yet. Nothing in `runs/` comes from it.
