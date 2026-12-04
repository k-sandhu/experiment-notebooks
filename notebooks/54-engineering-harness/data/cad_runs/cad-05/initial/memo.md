```json
{
  "revision": "R1",
  "option": "K15",
  "decision": "select_option",
  "metrics": {
    "total_length": 41,
    "total_bends": 6,
    "pull_index": 0.325444,
    "installed_cost": 95
  },
  "withdraw_previous_option": false
}
```

Release cad-05-R1 (layout-R1.csv, worksheet-R1.json, assemblies.csv). Assembly K15 is selected. B59, H65 and P36 are disqualified because the lead-west leg at y=11 (x 4 to 6) crosses keepout fixture-pad (4.6,10.6)-(5.4,11.4). W61 fails the pull-index limit of 1.25 (lead-west index 1.525). Of the remaining passing assemblies K15 has the lowest cost: 95, against U60 112.5, L24 115.4 and F62 120.2; N63, R64, T66 and V48 cost more still. K15 lead-west: length 22, 4 bends, index 0.271111. K15 lead-east: length 19, 2 bends, index 0.325444. Totals: length 41, bends 6, cost 41*2.0+6*1.0+7 = 95. Maximum index 0.325444 is within the 1.25 limit. This is the first issue of the selection, so no previously issued option is withdrawn.
