```json
{
  "revision": "R2",
  "option": "A3-B3-C3-D3-E3-E2-E1/A1-B1-B0-C0-D0-E0",
  "decision": "select_option",
  "metrics": {
    "total_length": 44.0,
    "total_bends": 3.0,
    "first_effort": 124.0,
    "second_effort": 174.0,
    "shared_edges": 0.0,
    "installed_cost": 558.0
  },
  "withdraw_previous_option": true
}
```

Select the R2 option and withdraw the previously issued R1 option. The governing sources are release cad-net-02-R2, panel-R2.csv, rules-R2.json and edges.csv. Ridge uses 6 edges, has length 24 dm, one bend and effort 124 against its limit of 260. Plain uses 5 edges, has length 20 dm, two bends and effort 174 against its limit of 355. Both routes obey edge directions, avoid the active closed keepout and stay within the nine-edge limit. They share no physical edges; their respective loads of 2 and 3 are within every used edge's capacity. Combined run charges are 55 and 70 credits, and installation on the distinct used edges is 433 credits, for 558 credits total. Enumeration of feasible route pairs gives this option the minimum combined installed cost.
