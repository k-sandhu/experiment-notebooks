```json
{
  "revision": "R2",
  "option": "L23",
  "decision": "select_option",
  "metrics": {
    "total_length": 78,
    "total_bends": 5,
    "fall_index": 0.416053,
    "installed_cost": 237.4
  },
  "withdraw_previous_option": true
}
```

Issue L23 replaces R1 V47. The signed change order tightens the index ceiling to 0.58 and relocates the fixture-pad keepout to x∈[6.2, 7.8]. Under R2 constraints, V47's rill-west centerline violates the new keepout (crosses at x=7, y∈[7.2, 8.8]). L23 delivers the lowest cost among compliant assemblies while maintaining both run indices within limit: rill-west 0.265789, rill-east 0.416053. Sources: cad-04-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv.
