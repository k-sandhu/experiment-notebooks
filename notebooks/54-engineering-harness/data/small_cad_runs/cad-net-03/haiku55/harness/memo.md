```json
{
  "revision": "R2",
  "option": "A1-A2-B2-C2-D2-D3-E3/A3-A2-B2-B1-C1-D1-E1-E2",
  "decision": "select_option",
  "metrics": {
    "total_length": 51,
    "total_bends": 7,
    "first_effort": 148,
    "second_effort": 222,
    "shared_edges": 1,
    "installed_cost": 706
  },
  "withdraw_previous_option": true
}
```

Change order applied under release cad-net-03-R2 (plan panel-R2.csv, method rules-R2.json, catalog edges.csv). This replaces the earlier R1 option A1-A2-B2-B3-C3-D3-E3/A3-B3-C3-C2-D2-E2-E1, which is withdrawn. Changes: the fixture keepout moved to x 8.25-8.75, y 1.75-2.25, so only that rectangle is drawn; the R1 keepout is inactive. The probe-blue end moved to E2 and the effort limits are now 260 (red) and 355 (blue). Capacity: the only shared edge is E05 (A2-B2, forward), carrying load 2+3=5 on cap 6; all other edges are single-run. The keepout bars E21 (C3-D3), so neither route uses it. Red (load 2) takes A1-A2-B2-C2-D2-D3-E3: length 24, 3 bends, drag sum 65, effort 148 <= 260. Blue (load 3) takes A3-A2-B2-B1-C1-D1-E1-E2: length 27, 4 bends, drag sum 62, effort 222 <= 355. Cost: red run 2*24+7*3=69; blue run 3*27+5*4=101; installation for 15 distinct edges is 536 (E05 counted once). Total 706. Alternatives checked and costlier: a blue route through C2 and D2 (E12/E19) is infeasible with red because both are cap 4, and rerouting red around it gives about 749; blue via B3 and a red route through C1-D1-D2 gave higher totals. The option string is not a tie, so the alphabetical tie rule does not apply. The R1 option is withdrawn and superseded by this R2 issue.
