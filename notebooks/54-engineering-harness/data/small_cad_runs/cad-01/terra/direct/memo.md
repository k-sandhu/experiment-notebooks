```json
{
  "revision": "R2",
  "option": "P32",
  "decision": "select_option",
  "metrics": {
    "total_length": 32.0,
    "total_bends": 4,
    "loss_index": 0.328157894737,
    "installed_cost": 106.6
  },
  "withdraw_previous_option": true
}
```

Issue P32 and withdraw the previously issued K11. The R2 fixture-pad intersects K11's west run. P32 clears the active keepout and is the lowest-cost assembly satisfying the 0.58 index limit. Each P32 run is 16 cm with two bends; the west index is 0.226315789474 and the east index is 0.328157894737. The combined cost is 32 × 2.8 + 4 × 2.0 + 9 = 106.600 exhibit credits. The east outlet has moved to y=8. Governing sources: cad-01-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv.
