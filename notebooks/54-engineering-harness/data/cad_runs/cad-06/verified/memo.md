```json
{
  "revision": "R2",
  "option": "V49",
  "decision": "select_option",
  "metrics": {
    "total_length": 88,
    "total_bends": 6,
    "pull_index": 0.423553,
    "installed_cost": 267.4
  },
  "withdraw_previous_option": true
}
```

Release cad-06-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv) supersedes R1. The change order moves the fixture-pad keepout to (34.2,7.2)-(35.8,8.8) and tightens the index limit from 1.25 to 0.58. The previously issued R1 option L25 is withdrawn. Its loom-west vertical at x=35 now crosses the new keepout, so L25 is disqualified. U61 is disqualified for the same reason. Every option has loom-west length 46 with 4 bends, so loom-west index is 50.8/capacity. That requires capacity of about 87.6 or more, which eliminates B60, F63, H66, P37 and W62. Of the options that pass both checks, V49 is cheapest at 267.4 credits. The others are N64 at 304.4, K16 at 306.6 and R65 at 316.8. T67 passes both checks too and costs more than all of these. V49 loom-west has length 46, 4 bends and index 0.334211. V49 loom-east has length 42, 2 bends and index 0.423553. Totals are length 88 and 6 bends. The maximum index of 0.423553 is under the 0.58 limit. V49 replaces the issued L25 option.
