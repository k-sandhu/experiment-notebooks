```json
{
  "revision": "R1",
  "option": "P34",
  "decision": "select_option",
  "metrics": {
    "total_length": 36,
    "total_bends": 5,
    "fall_index": 0.319,
    "installed_cost": 84
  },
  "withdraw_previous_option": false
}
```

Release cad-03-R1 (layout-R1.csv, worksheet-R1.json, assemblies.csv). Assembly P34 selected. B57, H63 and K13 are disqualified because the flume-west vertical at x=9 (y 4 to 6) crosses the closed fixture-pad keepout (8.6,4.6)-(9.4,5.4). W59 fails the 1.25 index limit (east index about 2.27). Among the remaining passing assemblies P34 has the lowest cost: 36*2.0 + 5*1.0 + 7 = 84, against 100.9 for U58 as next lowest. flume-west length 18, 2 bends, index (18+1.2)*1.0/90 = 0.2133. flume-east length 18, 3 bends, index (18+1.8)*1.45/90 = 0.319, the maximum and below the 1.25 limit. This is the first issue, so no earlier option is withdrawn.
