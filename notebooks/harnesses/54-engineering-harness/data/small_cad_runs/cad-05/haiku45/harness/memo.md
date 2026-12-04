```json
{
  "revision": "R2",
  "option": "P36",
  "decision": "select_option",
  "metrics": {
    "total_length": 42,
    "total_bends": 6,
    "pull_index": 0.4044736842105263,
    "installed_cost": 138.6
  },
  "withdraw_previous_option": true
}
```

Issue R2 revises the fixture layout and tightens the pull index limit from 1.25 to 0.58. The previously issued K15 assembly is withdrawn: its lead-west route segment (4,17)→(6,17) violates the new fixture-pad keepout at y ∈ [16.6, 17.4]. Among remaining feasible options satisfying both the index ceiling and keepout constraint, P36 is selected with the lowest installed cost of 138.6 credits. Maximum pull index 0.404474, well within the 0.58 limit. Computed from cad-05-R2, layout-R2.csv, worksheet-R2.json, and assemblies.csv.
