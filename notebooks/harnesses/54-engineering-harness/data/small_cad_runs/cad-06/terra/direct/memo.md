```json
{
  "revision": "R2",
  "option": "T67",
  "decision": "select_option",
  "metrics": {
    "total_length": 100.0,
    "total_bends": 8.0,
    "pull_index": 0.4633695652173913,
    "installed_cost": 293.6
  },
  "withdraw_previous_option": true
}
```

Issue T67 and withdraw previously issued L25: its west run intersects the revised fixture-pad keepout. T67 clears the active keepout and has the lowest unrounded cost among assemblies meeting the 0.58 index limit. Its west run is 46 cm with 4 bends and index 0.276086956522; its east run is 54 cm with 4 bends and index 0.463369565217, which governs. The installed cost is 100 × 2.4 + 8 × 4.2 + 20 = 293.6 exhibit credits. Sources: cad-06-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv.
