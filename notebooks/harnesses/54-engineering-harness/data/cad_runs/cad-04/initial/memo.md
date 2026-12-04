```json
{
  "revision": "R1",
  "option": "V47",
  "decision": "select_option",
  "metrics": {
    "total_length": 76,
    "total_bends": 5,
    "fall_index": 0.335111,
    "installed_cost": 164
  },
  "withdraw_previous_option": false
}
```

Sources: cad-04-R1 (layout-R1.csv, worksheet-R1.json, assemblies.csv). Selected V47, the lowest-cost assembly passing keepout and index checks. B58, H64 and L23 are disqualified because the rill-west vertical leg at x=19 crosses the fixture-pad keepout (x 18.2-19.8, y 7.2-8.8). W60 fails the index limit (rill-west 1.2625 > 1.25). V47 rill-west: length 38, 2 bends, index 0.224444. rill-east: length 38, 3 bends, index (38+3.6)*1.45/180 = 0.335111 (maximum, limit 1.25). Totals: length 76, bends 5, cost 76*2.0+5*1.0+7 = 164. Next-best passing options: U59 at 197.5, K14 at 197.9, F61 at 208. No earlier option was issued, so nothing is withdrawn.
