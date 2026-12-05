```json
{
  "revision": "R2",
  "option": "P36",
  "decision": "select_option",
  "metrics": {
    "total_length": 42,
    "total_bends": 6,
    "pull_index": 0.4044736842105263,
    "installed_cost": 138.6
  },
  "withdraw_previous_option": true
}
```

Change order issues P36 in place of K15 (R1). Sources: release cad-05-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv. The R2 fixture-pad keepout moved to y 16.6 to 17.4, and the tighter index ceiling is 0.58. K15 and U60 are disqualified because their lead-west horizontal run at y=17 lies inside the keepout. B59, F62, H65, L24 and W61 fail the ceiling on lead-west (index above 0.58). N63 (cost 158.8), R64 (161.8), T66 (168.8) and V48 (159.4) pass both checks but cost more than P36 (138.6). Selected P36 has lowest unrounded cost. Total length is 42 (22 west + 20 east), total bends 6, and the maximum run index is the lead-east run at 0.404474 (lead-west 0.321053). The K15 issue from R1 is withdrawn because it no longer passes the R2 keepout and ceiling. Total length, bends and cost match the independent recomputation.
