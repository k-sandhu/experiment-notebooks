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

Change order applied on release cad-01-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). Limit tightened to 0.58; tray-east second outlet moved; fixture-pad keepout reserved at x 3.6-4.4, y 4.6-5.4 (R1 keepout superseded). Previously issued K11 is withdrawn: its tray-west riser at x=4 touches the new keepout boundary, so it is disqualified. U56 is also disqualified for the same reason (riser at x=4). Other failures: B55, W57 (run index above 0.58 at capacity 14 and 16); F58, H61, L20 (tray-east index 0.66 to 0.99). Passing assemblies by unrounded cost: P32 106.6, V44 122.4, N59 126.2, R60 129.0, T62 136.4. P32 is lowest. Its maximum run index is tray-east at 0.328158 (tray-west 0.226316), below the 0.58 limit. Totals: length 32.0, bends 4, cost = 32*2.8 + 4*2.0 + 9 = 106.6.
