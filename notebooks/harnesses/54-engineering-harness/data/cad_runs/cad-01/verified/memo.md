```json
{
  "revision": "R2",
  "option": "P32",
  "decision": "select_option",
  "metrics": {
    "total_length": 32,
    "total_bends": 4,
    "loss_index": 0.3281578947368421,
    "installed_cost": 106.6
  },
  "withdraw_previous_option": true
}
```

Decision: select_option P32 for revision R2 (release cad-01-R2; sources layout-R2.csv, worksheet-R2.json, assemblies.csv). This supersedes and withdraws the previously issued R1 option K11, per the signed change order (second outlet moved to y=8, fixture-pad keepout relocated to x 3.6-4.4, y 4.6-5.4, index limit tightened to 0.58). Keepout screening: the tray-west vertical at x=4 crosses the new fixture-pad in K11 and U56, so both are disqualified (K11 was the R1 selection). Index check against the 0.58 limit: B55 fails (west index 1.229), W57 fails (west index 1.075), F58 fails (east 0.7995), H61 fails (east 0.986), and L20 fails (east 0.6563). Passing assemblies and costs: P32 106.6, V44 122.4, N59 126.2, R60 130.8, T62 136.4. P32 has the lowest cost. P32 totals: length 32 (west 16, east 16) and 4 bends (2 per run). Cost is 32*2.8 + 4*2.0 + 9 = 106.6 credits. Run indices: tray-west (16+2*0.6)*1.0/76 = 0.226316; tray-east (16+2*0.6)*1.45/76 = 0.328158. The maximum index is 0.328158, within the 0.58 limit. Units are plan units (1 cm each), unconverted.
