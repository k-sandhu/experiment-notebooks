```json
{
  "revision": "R2",
  "option": "P36",
  "decision": "select_option",
  "metrics": {
    "total_length": 42,
    "total_bends": 6,
    "pull_index": 0.404473684,
    "installed_cost": 138.6
  },
  "withdraw_previous_option": true
}
```

Change order applied under cad-05-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). Replaces issued option K15 (R1), which is withdrawn. K15 fails in R2 because its lead-west horizontal run at y=17 (x 4 to 6) crosses the relocated fixture-pad keepout (4.6, 16.6)-(5.4, 17.4). The R2 limit tightened to 0.58. Among assemblies passing both the keepout and index checks (N63, P36, R64, T66, V48), P36 has the lowest unrounded cost, 138.6 credits. Its lead-west run is 22 units with 4 bends (index 0.321053). Its lead-east run is 20 units with 2 bends (index 0.404474, the maximum run index). Both runs clear the 0.58 limit. Other options fail: B59, W61 (index above limit), F62, H65, L24 (lead-west index above 0.58), and U60 (keepout crossing). Total length is 42 and total bends are 6.
