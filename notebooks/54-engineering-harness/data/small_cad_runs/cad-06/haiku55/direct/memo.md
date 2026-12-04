```json
{
  "revision": "R2",
  "option": "V49",
  "decision": "select_option",
  "metrics": {
    "total_length": 88,
    "total_bends": 6,
    "pull_index": 0.42355263,
    "installed_cost": 267.4
  },
  "withdraw_previous_option": true
}
```

Change order issues R2 (cad-06-R2) and supersedes R1 option L25, which is withdrawn. Under R2 the fixture-pad keepout moved to x 34.2-35.8, y 7.2-8.8. L25's west run has a vertical segment at x=35 from y=6 to y=10, which crosses the keepout boundary, so L25 is disqualified. Under R2 the index ceiling tightened to 0.58. Run indices: loom-west (46 + 4 bends x 1.2) x 1.0 / 152 = 0.334211; loom-east (42 + 2 bends x 1.2) x 1.45 / 152 = 0.423553; maximum 0.42355263, which is within 0.58. Candidates that pass both checks: K16 (cost 306.6), N64 (304.4), R65 (316.8), T67 (293.6), V49 (267.4). B60, F63, H66, P37 and W62 fail the west index (above 0.58); U61 and L25 fail the keepout. V49 has the lowest unrounded cost (267.4), so it is selected. Totals: 88.0 length, 6 bends, 267.4 credits (88 x 2.8 + 6 x 2.0 + 9 fixed). Sources: cad-06-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv.
