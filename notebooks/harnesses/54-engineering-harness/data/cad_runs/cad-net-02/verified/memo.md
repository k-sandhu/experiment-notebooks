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

Release cad-net-02-R2 (plan panel-R2.csv, method rules-R2.json, catalog edges.csv) supersedes R1. The R1 option A3-A2-B2-C2-D2-E2-E1/A1-B1-C1-D1-D2-E2-E3 was issued earlier and is withdrawn, because the plain run's end moved from E3 to E0, the fixture keepout moved to (8.75,8.25)-(9.25,8.75), and the effort limits changed to 260 (ridge) and 355 (plain). Selected option: A3-B3-C3-D3-E3-E2-E1/A1-B1-B0-C0-D0-E0. Ridge: 24 dm, 1 bend, effort 2*(59+3*1)=124 (limit 260). Plain: 20 dm, 2 bends, effort 3*(52+3*2)=174 (limit 355). Combined: 44 dm, 3 bends, 0 shared edges. Capacity: the runs share no edge, so each edge carries only one run (load 2 or 3), and every used edge has capacity of at least 4. Routing: forward edges are used only in their a-to-b direction, and the both-direction edges E09, E30 and E31 are used in one direction each. No node repeats and each run has 6 or fewer edges, within the 9-edge limit. The new keepout touches the x=9 column between C2 and D2 (E19 and E25 area), and no chosen edge touches it. Cost: ridge 2*24+7*1=55, plain 3*20+5*2=70, installation ridge edges E07, E14, E21, E28, E31, E30 = 246, plain edges E03, E09, E08, E15, E22 = 187, so installation is 433. Installed cost = 55+70+433 = 558 credits. The minimum-cost result comes from an independent recomputation of the R2 documents. I verified the metrics by hand but did not run my own exhaustive search.
