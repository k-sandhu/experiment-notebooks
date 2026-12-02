```json
{
  "revision": "R2",
  "option": "L23",
  "decision": "select_option",
  "metrics": {
    "total_length": 78,
    "total_bends": 5,
    "fall_index": 0.415921052632,
    "installed_cost": 237.4
  },
  "withdraw_previous_option": true
}
```

Reissue: R2 layout moved the fixture-pad keepout from (18.2–19.8, 7.2–8.8) to (6.2–7.8, 7.2–8.8), disqualifying the previously issued V47 assembly due to rill-west crossing the new fixture footprint at x=7, y∈[7.2,8.8]. Applied the tighter fall_index ceiling of 0.58. Among six remaining assemblies passing the revised constraints, L23 offers the lowest cost at 237.4 credits with a maximum run index of 0.4159 (rill-east). Sources: cad-04-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv.
