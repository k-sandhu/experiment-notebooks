```json
{
  "revision": "R2",
  "option": "A3-B3-C3-D3-E3-E2-E1/A1-B1-B0-C0-D0-E0",
  "decision": "select_option",
  "metrics": {
    "total_length": 44,
    "total_bends": 3,
    "first_effort": 124,
    "second_effort": 174,
    "shared_edges": 0,
    "installed_cost": 558
  },
  "withdraw_previous_option": true
}
```

Supersedes R1 option A3-B3-B2-C2-D2-E2-E1/A1-A2-A3-B3-C3-D3-E3, which is withdrawn. Governing sources: release cad-net-02-R2, plan panel-R2.csv, method rules-R2.json, catalog edges.csv. The R2 fixture-footprint (x 8.75-9.25, y 8.25-8.75) closes edge E19 (C2-D2), which the R1 ridge route used, so that route is barred. The R2 relocated plain terminal is E0, not E3. Capacity: ridge load 2 and plain load 3 never share an edge, so every edge is within capacity (largest single-run load 3 against caps of 4 or 6). Ridge (A3 to E1, 6 edges, 24 dm, 1 bend): effort 2*(59+3*1)=124, within 260; cost 2*24+7*1=55. Plain (A1 to E0, 5 edges, 20 dm, 2 bends): effort 3*(52+3*2)=174, within 355; cost 3*20+5*2=70. Installation of the 11 distinct edges totals 433 (ridge 246, plain 187), with no shared edges. Installed cost = 55+70+433 = 558. Ridge routing is the cheapest among monotone down-left paths: the other 14 monotone options cost more in installation (lowest alternative 337 plus a larger route cost). Plain routing: the B1-B0 horizontal option was cheapest in installation (187) among monotone paths. Non-monotone alternatives were only partly checked and were not found cheaper.
