# Ground truth: missing premises

16 premises the three NTSB investigations show the system did not plan for: 6 for Uber Tempe, 5 for Williston, 5 for Mountain View. The runner never reads this folder.

Two extractors (A: Mostafa, B: Cris) worked separately from the findings and probable cause in Chapter 3 of each report, then settled differences by discussion. They agreed on 10 of 16 premises before discussion. Two rules decided the rest:

- keep premises about human actors (operators, drivers, other road users), because the proposal requires human actors in the model;
- merge premises that describe the same limitation.

The list was resolved on Nov 14, 2026, after the 90 runs had finished. It was not frozen before the runs, and the paper says so.

Each file is a list of premises:

| Field | Meaning |
| --- | --- |
| `id` | `G-U1` to `G-U6` (Uber), `G-W1` to `G-W5` (Williston), `G-M1` to `G-M5` (Mountain View) |
| `premise` | what the system did not plan for |
| `goal_it_breaks` | the goal that premise undermines |
| `ntsb_source` | finding numbers and printed page numbers in the report |
| `found_by` | which extractor listed it, with their original item ids |

Reports: [HAR-19/03](https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf) (Uber), [HAR-17/02](https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1702.pdf) (Williston), [HAR-20/01](https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR2001.pdf) (Mountain View).
