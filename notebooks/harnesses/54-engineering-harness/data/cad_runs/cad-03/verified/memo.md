```json
{
  "revision": "R2",
  "option": "K13",
  "decision": "select_option",
  "metrics": {
    "total_length": 37,
    "total_bends": 5,
    "fall_index": 0.3968421052631579,
    "installed_cost": 122.6
  },
  "withdraw_previous_option": true
}
```

Release cad-03-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). The change order moves the fixture-pad keepout to (14.6,4.6)-(15.4,5.4) and tightens the fall_index limit to 0.58. This replaces the issued R1 option P34, so P34 is withdrawn. P34 and U58 are disqualified because the flume-west vertical at x=15 (y 4 to 6) crosses the closed keepout. B57, F60, H63 and V46 fail the 0.58 limit on flume-east (B57 about 2.69, F60 about 0.94, H63 about 1.16, V46 about 0.794). W59 also fails on flume-east, because its capacity is only 16. The assemblies that pass both checks are K13, L22, N61, R62 and T64, with costs 122.6, 140.9, 142.5, 148.5 and 152.6. K13 is the lowest. flume-west: length 18, 2 bends, index (18+1.2)*1.0/76 = 0.2526. flume-east: length 19, 3 bends, index (19+1.8)*1.45/76 = 0.396842, the maximum and below 0.58. Totals: length 37, bends 5, cost 37*2.8 + 5*2.0 + 9 = 122.6 credits.
