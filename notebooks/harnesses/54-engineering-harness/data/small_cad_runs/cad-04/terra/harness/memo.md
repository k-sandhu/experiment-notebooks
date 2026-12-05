```json
{
  "revision": "R2",
  "option": "L23",
  "decision": "select_option",
  "metrics": {
    "total_length": 78.0,
    "total_bends": 5.0,
    "fall_index": 0.4159210526315789,
    "installed_cost": 237.4
  },
  "withdraw_previous_option": true
}
```

Issue L23 and withdraw the previously issued V47: its west run intersects the new fixture-pad keepout. L23 clears the active keepout and has the lowest unrounded cost among assemblies satisfying the 0.58 index limit. The west run is 38 dm with 2 bends and an index of 0.2657894736842105; the east run is 40 dm with 3 bends and an index of 0.4159210526315789. The combined 78 dm and 5 bends cost 237.4 exhibit credits. The east outlet and fixture footprint reflect the signed change order. Sources: cad-04-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv.
