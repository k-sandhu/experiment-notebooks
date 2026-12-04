```json
{
  "revision": "R1",
  "option": "A3-A2-B2-C2-D2-E2-E1/A1-B1-C1-D1-D2-E2-E3",
  "decision": "select_option",
  "metrics": {
    "total_length": 48,
    "total_bends": 5,
    "first_effort": 128,
    "second_effort": 171,
    "shared_edges": 1,
    "installed_cost": 636
  },
  "withdraw_previous_option": false
}
```

Release cad-net-02-R1 (plan panel-R1.csv, method rules-R1.json, catalog edges.csv) is issued as R1. This is a first issue, so nothing is withdrawn. Selected option: A3-A2-B2-C2-D2-E2-E1/A1-B1-C1-D1-D2-E2-E3. Ridge: 24 dm, 2 bends, effort 2*(58+3*2)=128 (limit 290). Plain: 24 dm, 3 bends, effort 3*(48+3*3)=171 (limit 400). Combined: 48 dm, 5 bends, 1 shared edge. Capacity: the only shared edge is E26 (D2 to E2, capacity 6, combined load 5). Edges with capacity 4 cannot carry both runs (load 5). That rules out the cheap right-hand ridge route A3-B3-C3-D3-E3-E2-E1, because it uses both E28 and E31, which are the only edges into E3, so the plain run could not finish. Routing: the keepout fixture-footprint bars E08 (B0 to C0), and no chosen edge touches it. Forward edges are used only downward. Cost: ridge 2*24+7*2=62, plain 3*24+5*3=87, and installation for the 11 distinct edges is 244 for ridge plus 243 for the plain-only edges (E26 counted once), 487 in total. Installed cost = 62+87+487 = 636 credits. Alternatives I compared cost more: plain via B2, C2, C3 and D3 totals 641 with the same ridge, and ridge via A3-B3-B2 totals 649 or more. Best-found by manual enumeration, not by an exhaustive program search.
