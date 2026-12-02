```json
{
  "revision": "R2",
  "option": "P36",
  "decision": "select_option",
  "metrics": {
    "total_length": 42,
    "total_bends": 6,
    "pull_index": 0.404474,
    "installed_cost": 138.6
  },
  "withdraw_previous_option": true
}
```

Release cad-05-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). Change order: the fixture-pad keepout moved to (4.6,16.6)-(5.4,17.4), the second outlet moved from x=9 to x=8, and the pull-index limit tightened from 1.25 to 0.58. Previously issued R1 option K15 is withdrawn: its lead-west leg at y=17 (x 4 to 6) crosses the new keepout. U60 is disqualified for the same reason. B59, F62, H65, L24 and W61 fail the 0.58 limit on lead-west (indices 1.743, 0.660, 0.813, 0.642 and 1.525). Passing assemblies by cost: P36 138.6, N63 158.8, V48 159.4, R64 161.8, T66 168.8. P36 is lowest. P36 lead-west: length 22, 4 bends, index 0.321053. P36 lead-east: length 20, 2 bends, index 0.404474. Totals: length 42, bends 6, cost 42*2.8+6*2.0+9 = 138.6. Maximum index 0.404474 is within the 0.58 limit. P36 clears the keepout.
