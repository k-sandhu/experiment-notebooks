```json
{
  "revision": "R2",
  "option": "K13",
  "decision": "select_option",
  "metrics": {
    "total_length": 37,
    "total_bends": 5,
    "fall_index": 0.396842,
    "installed_cost": 122.6
  },
  "withdraw_previous_option": true
}
```

Release cad-03-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). The change order moves the second outlet to (3,7), moves the fixture-pad keepout to (14.6,4.6)-(15.4,5.4) and tightens the index limit to 0.58. Previously issued R1 option P34 is withdrawn and replaced by K13. P34 and U58 are disqualified because the flume-west vertical at x=15 (y 4 to 6) crosses the closed keepout. B57, F60, H63, V46 and W59 fail the 0.58 limit (east indices about 2.69, 0.94, 1.17, 0.79 and 2.36). The passing assemblies are K13, L22, N61, R62 and T64, with costs of 122.6, 140.9, 142.5, 145.4 and 152.6, so K13 is the cheapest. K13 flume-west: length 18, 2 bends, index (18+1.2)*1.0/76 = 0.2526. K13 flume-east: length 19, 3 bends, index (19+1.8)*1.45/76 = 0.396842, which is the maximum and is under the 0.58 limit. Totals: length 37, 5 bends. Cost: 37*2.8 + 5*2.0 + 9 = 122.6 credits. All coordinates are in plan units (1 unit = 1 dm).
