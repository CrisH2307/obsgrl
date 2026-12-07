# ObsGRL

Obstacle-aware LLM goal modeling for implicit safety requirements. Final project for ENGR 5510G (Foundations of Software Engineering), Ontario Tech University, Fall 2026.

Safety requirements often fail because of assumptions nobody wrote down. In the 2018 Uber ATG crash, operators were trained that pedestrians cross mid-block, but the driving system had no goal for it (NTSB HAR-19/03, pp. 28, 39). ObsGRL tests whether an LLM recovers such unstated premises better when it is made to ask how each goal can fail, using obstacle analysis from goal-oriented requirements engineering, than when it is simply asked for missing requirements.

## How it works

For each case description, ObsGRL makes three LLM calls in a row:

1. **Goal extraction.** The model writes actors and goals in textual GRL (TGRL).
2. **Obstacle generation.** For each goal it proposes obstacles, using the guide words omission, commission, too early and too late, and names the premise each obstacle breaks.
3. **Requirement generation.** One new requirement per obstacle.

It is compared with two baselines:

| Condition | What it does | Items the raters score |
| --- | --- | --- |
| `b1` | one prompt: list the 10 most important missing requirements | requirements |
| `b2` | stage 1 only: build a goal model | goals |
| `obsgrl` | stages 1 to 3 | requirements, each with its obstacle and premise |

Every condition returns at most 10 items. Prompts live in `prompts/` and are frozen at `PROMPT_VERSION = "v1"` (git tag `prompts-v1`).

## Cases and ground truth

Three NTSB automated-driving investigations: Uber ATG, Tempe 2018 (HAR-19/03); Tesla Autopilot, Williston 2016 (HAR-17/02); Tesla Autopilot, Mountain View 2018 (HAR-20/01). The model only sees a pre-crash system description in `cases/`, written from the factual sections of each report, with no findings or probable cause.

The answer key is in `ground_truth/`: 16 premises the reports show the systems did not plan for, reconciled from two independent extractions. See `ground_truth/README.md` for how it was built and its limits.

## Results

90 runs: 3 conditions x 3 cases x 5 runs x 2 models (GPT-6 Luna and gpt-oss-120b, both through OpenRouter).

| | B1 | B2 | ObsGRL |
| --- | --- | --- | --- |
| Recall of missing premises | 0.60 | 0.07 | 0.62 |
| Items rated fully valid | 81.7% | 82.3% | 70.3% |
| Run stability (Jaccard of matched premises) | 0.61 | 0.59 | 0.57 |

ObsGRL recovers far more premises than goal extraction alone (Wilcoxon, p < 0.001) but not reliably more than direct prompting (12 wins, 12 losses, 6 ties, p = 0.59). It helped most on Uber (0.65 against 0.42 for B1) and did worse on Mountain View (0.62 against 0.82). Its extra obstacles also produce more items that are only partly valid.

Recall matching and validity ratings were done outside this repository, and the numbers above come from that evaluation. The repository holds everything needed to inspect the outputs: every prompt, raw reply and setting is saved in `runs/`.

## The GRL model

The v1 pipeline asks for TGRL, but in 29 of 30 ObsGRL runs the model it returns has no links between goals: it is a list of goals grouped by actor, and stage 2 only reads that list. [`docs/grl-model.md`](docs/grl-model.md) shows this output next to a reference GRL model of the Uber case derived from the NTSB report, with AND/OR refinements, the design decisions ATG made as OR alternatives, and their contributions to safety softgoals. Five of the six Uber premises sit on such a decision or on a missing goal, which a flat goal list cannot represent. The same page covers whether stage 2 can recover what stage 1 missed, and what v2 changes.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then add OPENROUTER_API_KEY
```

Model names and per-model options live in `src/config.py`. GPT-6 Luna takes no temperature setting, so its runs record `temperature: null`; gpt-oss-120b runs at 0.7 with JSON mode.

## Run

```bash
python -m src.runner --all --model fake --runs 2                                       # offline test, no key
python -m src.runner --condition obsgrl --case uber_2018 --model gpt-oss-120b --runs 1   # one run
python -m src.runner --all --model gpt-oss-120b                                        # 45 runs
python -m src.runner --all --model gpt-6-luna                                          # 45 runs
```

Output goes to `runs/<condition>/<case>/<model>/run_<n>.json`. Finished runs are skipped, so you can stop and restart. Failed runs are saved with `"ok": false` and retried on the next run.

## Analysis

```bash
python analysis/metrics.py                 # TGRL validity and item-level run stability
python -m analysis.grl_evidence            # links in the TGRL, obstacles per goal, concerns stage 1 missed
python -m analysis.compare_reference       # Uber runs against the reference GRL model
python -m analysis.draw_run runs/obsgrl/uber_2018/gpt-6-luna/run_1.json | dot -Tpng -o model.png
```

`metrics.py` measures stability by word overlap between items. That is a different measure from the matched-premise Jaccard in the results table.

## Layout

```
cases/          pre-crash system descriptions, one per case (cases/v2: draft, not run)
prompts/        B1, B2 and the three ObsGRL stage prompts (prompts/v2: draft, not run)
src/            config, LLM client, conditions, TGRL check, runner
runs/           the 90 run files
ground_truth/   the 16 reference premises
analysis/       metrics, GRL evidence, run diagrams
docs/           the GRL model write-up, the reference model in TGRL, figures
```

## Limitations

- The ground truth was resolved after the runs finished, so it was not frozen beforehand.
- The NTSB reports are public, and the models may have seen them in training. All conditions get the same input, so the comparison between them holds, but absolute recall may be inflated.
- The two models ran with different temperature settings.
- Three cases are too few to generalise from. Treat the results as exploratory.
