```json
{
  "revision": "R2",
  "option": "P32",
  "decision": "select_option",
  "metrics": {
    "total_length": 32,
    "total_bends": 4,
    "loss_index": 0.328158,
    "installed_cost": 106.6
  },
  "withdraw_previous_option": true
}
```

Decision: select_option P32 for revision R2 (release cad-01-R2; sources layout-R2.csv, worksheet-R2.json, assemblies.csv). Change: the fixture-pad keepout moved to x 3.6-4.4, y 4.6-5.4 and the index limit tightened from 1.25 to 0.58. The previously issued R1 option K11 is withdrawn: its tray-west vertical at x=4 (y 4 to 6) crosses the new fixture-pad, and U56 has the same conflict. Index screening (limit 0.58): B55 fails (west 1.228571), F58 fails (east 0.799459), H61 fails (east 0.986), L20 fails (east 0.656316), W57 fails (capacity 16, far over limit). Passing assemblies and cost: P32 106.6, V44 122.4, N59 126.2, R60 129.0, T62 136.4. P32 has the lowest cost. P32 totals: length 32 (west 16, east 16), 4 bends (2 per run). Run indices: tray-west (16+2*0.6)*1.0/76 = 0.226316; tray-east (16+2*0.6)*1.45/76 = 0.328158. The maximum, 0.328158, is within the 0.58 limit. Cost = 32*2.8 + 4*2.0 + 9 = 106.6 credits.
