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

Change order replaces issued option P34 (R1) with K13 under cad-03-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). R2 moves the second outlet and adds fixture-pad at x 14.6-15.4, y 4.6-5.4; the tighter limit is 0.58. P34 and U58 are disqualified because their flume-west vertical at x=15 crosses the closed fixture-pad rectangle. B57, H63 and W59 fail the flume-west index (19.2/capacity exceeds 0.58 for capacity below about 33.1). F60 and V46 fail the flume-east index (0.940541 and 0.793684). Passing options were K13 (122.6), L22 (140.9), N61 (142.5), R62 (145.4) and T64 (152.6); K13 has the lowest unrounded cost. Maximum run index is the flume-east run at 0.396842 (flume-west 0.252632). Metrics: length 18 + 19 = 37.0, bends 2 + 3 = 5, cost 37*2.8 + 5*2.0 + 9 = 122.6.
