```json
{
  "revision": "R2",
  "option": "K15",
  "decision": "select_option",
  "metrics": {
    "total_length": 40,
    "total_bends": 6,
    "pull_index": 0.5122222222222222,
    "installed_cost": 93
  },
  "withdraw_previous_option": true
}
```

Revised R2 issue: reselect K15 from the governing sources (cad-05-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv). Both prescribed routes avoid the active fixture-pad keepout; the maximum run pull index is 0.5122222222222222, within the 0.58 limit. K15 is the lowest-cost feasible assembly at 93 exhibit credits. This replaces the previously issued R1 K15 geometry and calculation; the outlet moved from x=9 to x=8 and the fixture-pad reservation moved to y=16.6–17.4.
