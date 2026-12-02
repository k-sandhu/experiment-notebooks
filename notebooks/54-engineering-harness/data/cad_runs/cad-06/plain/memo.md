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

Release cad-06-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). The change order moves the fixture pad to (34.2,7.2)-(35.8,8.8), moves the loom-east outlet to y=14, and tightens the index limit from 1.25 to 0.58. L25 (issued in R1) and U61 are disqualified because their loom-west vertical at x=35 crosses the new keepout. L25 is therefore withdrawn and replaced by V49. Every option has loom-west length 46 with 4 bends, so index 50.8/capacity; B60, F63, H66, P37 and W62 exceed 0.58 on loom-west alone. Passing options and costs: V49 267.4, T67 293.6, N64 304.4, K16 306.6, R65 316.8. V49 is cheapest: loom-west length 46 with 4 bends (index 0.334211), loom-east length 42 with 2 bends (index 0.423553 = (42+2*1.2)*1.45/152). Maximum index 0.423553 is below 0.58. Total length 88, total bends 6, cost = 88*2.8 + 6*2.0 + 9 = 267.4 credits.
