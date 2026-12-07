# v2 drafts (not run)

Nothing in `runs/` uses these files, and the runner does not read them.

- `s1_extract_grl.txt` asks stage 1 for a full GRL model: goals, softgoals, tasks, AND/OR decompositions with the chosen alternative, and help/hurt contributions. Its output is shaped so it can be compared directly with `docs/uber_reference.tgrl`.
- `cases/v2/uber_2018.md` adds a "Design choices" section to the Uber description, stating ATG's four decisions as plain facts (NTSB pp. 13, 22, 29, 39-40).

The v2 case gives the model more information than v1, so v2 recall cannot be compared with v1 as if only the method had changed. A fair comparison runs both the v1 and v2 pipelines on the v2 cases.
