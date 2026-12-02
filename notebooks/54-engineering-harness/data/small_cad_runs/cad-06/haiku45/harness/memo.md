```json
{
  "revision": "R2",
  "option": "V49",
  "decision": "select_option",
  "metrics": {
    "total_length": 88,
    "total_bends": 6,
    "pull_index": 0.42355263157894735,
    "installed_cost": 267.4
  },
  "withdraw_previous_option": true
}
```

Issue R2 with V49. Design changes per change order: outlet-2 moved to y=14, fixture-pad keepout added at [34.2–35.8, 7.2–8.8], pull-index limit tightened from 1.25 to 0.58. V49 passes all constraints with pull_index 0.423553 ≤ 0.58 and avoids keepout geometry. Provides lowest cost (267.4 credits) among valid assemblies; next candidates are T67 (284.0), N64 (304.4), K16 (306.6). Withdraw R1 L25: its vertical segment (35.0, 6.0)→(35.0, 10.0) now crosses the fixture-pad boundary. Computed from cad-06-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv.
