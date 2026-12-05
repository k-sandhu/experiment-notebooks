```json
{
  "revision": "R1",
  "option": "L25",
  "decision": "select_option",
  "metrics": {
    "total_length": 86,
    "total_bends": 6,
    "pull_index": 0.341556,
    "installed_cost": 185
  },
  "withdraw_previous_option": false
}
```

Release cad-06-R1 (layout-R1.csv, worksheet-R1.json, assemblies.csv). Active keepout: fixture-pad (22.2,7.2)-(23.8,8.8). B60, H66 and V49 are disqualified because their loom-west vertical at x=23 crosses the keepout. Of the rest, all pass the 1.25 index limit except possibly W62, which is not competitive on cost. L25 has the lowest cost at 185 credits: loom-west length 46 with 4 bends, loom-east length 40 with 2 bends, total length 86 and 6 bends. Indices at capacity 180 are 0.282222 (west) and 0.341556 (east); the maximum is 0.341556, well under 1.25. The next-cheapest passing option is U61 at 219.6, then P37 at 223.4. No earlier option had been issued, so nothing is withdrawn.
