```json
{
  "revision": "R2",
  "option": "L23",
  "decision": "select_option",
  "metrics": {
    "total_length": 78,
    "total_bends": 5,
    "fall_index": 0.415921,
    "installed_cost": 237.4
  },
  "withdraw_previous_option": true
}
```

Sources: cad-04-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). The change order moves the fixture-pad keepout to x 6.2-7.8, y 7.2-8.8 and tightens the index limit to 0.58. The R1 selection V47 is withdrawn and replaced by L23. V47 and U59 are disqualified because their rill-west vertical leg at x=7 crosses the new keepout. B58 (capacity 28), W60 (capacity 32) and H64 (capacity 60) fail the 0.58 index limit. F61 (rill-east index 0.98) and K14 (0.831800) also fail. Passing options by cost: L23 237.4, T65 265.4, P35 272.1, N62 274.1, R63 283.1. L23 is the lowest. rill-west: length 38, 2 bends, index 40.4/152 = 0.265789. rill-east: length 40, 3 bends, index (40+3.6)*1.45/152 = 0.415921 (maximum, limit 0.58). Totals: length 78, bends 5, cost 78*2.8 + 5*2.0 + 9 = 237.4.
