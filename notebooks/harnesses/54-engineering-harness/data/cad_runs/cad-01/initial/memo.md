```json
{
  "revision": "R1",
  "option": "K11",
  "decision": "select_option",
  "metrics": {
    "total_length": 31,
    "total_bends": 4,
    "loss_index": 0.261,
    "installed_cost": 73
  },
  "withdraw_previous_option": false
}
```

Decision: select_option K11 for revision R1 (release cad-01-R1; sources layout-R1.csv, worksheet-R1.json, assemblies.csv). Keepout screening: the active keepout fixture-pad (x 9.6-10.4, y 4.6-5.4) is crossed by the tray-west vertical at x=10 in B55, H61 and P32, so those are disqualified. Index check: W57 fails because its tray-east index is about 1.94, above the 1.25 limit. B55 would also fail, with a west index of 1.23 and an east index well over the limit. Among the remaining assemblies K11 has the lowest cost. K11 cost is 31*2.0 + 4*1.0 + 7 = 73.0 credits, against 88.4 for L20, 89.3 for U56 and 94.2 for F58. K11 totals: length 31 (west 16, east 15) and 4 bends (2 per run). Run indices: tray-west (16+2*0.6)*1.0/90 = 0.191111; tray-east (15+2*0.6)*1.45/90 = 0.261000. The maximum is 0.261000, within the 1.25 limit. No earlier option is known to have been issued, so nothing is withdrawn.
