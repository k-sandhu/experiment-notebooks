```json
{
  "revision": "R2",
  "option": "K13",
  "decision": "select_option",
  "metrics": {
    "total_length": 37,
    "total_bends": 5,
    "fall_index": 0.396842105,
    "installed_cost": 122.6
  },
  "withdraw_previous_option": true
}
```

Change order applied to release cad-03-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). The second outlet moved and the fixture-pad keepout moved to x 14.6-15.4, y 4.6-5.4. The tighter index limit is 0.58. Issued option P34 under R1 is withdrawn because its west run has a vertical at x=15 (y 4 to 6) that crosses the new keepout. U58 is disqualified for the same reason. B57, F60, H63, V46 and W59 fail the index limit (east-run index above 0.58). R62 (cost 145.4), N61 (142.5), T64 (152.6) and L22 (140.9) pass but cost more. K13 passes both checks at the lowest cost, 122.6 credits. Its maximum run index is 0.396842105 (flume-east: (19 + 3*0.6)*1.45/76). Totals are 37.0 plan units and 5 bends, with installed cost 122.6 credits.
