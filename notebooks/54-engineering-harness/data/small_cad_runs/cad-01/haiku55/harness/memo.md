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

Change order applied to R2 (sources: cad-01-R2, layout-R2.csv, worksheet-R2.json, assemblies.csv). Limit tightened to 0.58; the R1 fixture-pad is replaced by the R2 footprint at x 3.6-4.4, y 4.6-5.4 (the only active keepout). Previously issued K11 is withdrawn: its tray-west vertical segment at x=4 (y 4 to 6) crosses the new keepout, so it is disqualified. B55 (west index 17.2/14 = 1.228571) and W57 (west index 17.2/16 = 1.075) fail the limit on the west run. F58 (east 0.799459), H61 (east 0.986), and L20 (east 0.656316) fail the east run. U56 is disqualified by the keepout as well. N59 (cost 126.2), R60 (cost 129.0), T62 (cost 136.4), and V44 (cost 122.4) pass but cost more. P32 passes both runs with the lowest cost, 106.6. The selected assembly's maximum run index is the east run at 0.3281578947368421, below the 0.58 limit. The west run index is 0.2263157894736842. The moved second outlet is at (14, 8) and the vertices are used in listed order.
