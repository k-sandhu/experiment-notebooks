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

Release cad-net-03-R2 (R2) governs. Sources: plan panel-R2.csv, method rules-R2.json, catalog edges.csv. The signed change order moves the second terminal to E2, moves the fixture, and revises the effort limits. This supersedes and withdraws the issued R1 option A1-A2-B2-B3-C3-D3-E3/A3-B3-C3-C2-D2-E2-E1.

Decision: select_option. Metrics: total_length 51 cm, total_bends 7, first_effort (probe-red) 148, second_effort (probe-blue) 222, shared_edges 1, installed_cost 706 credits.

Routes: probe-red A1-A2-B2-C2-D2-D3-E3 (edges E04,E05,E12,E19,E27,E28; length 24, 3 bends, effort 2*(65+9)=148 against the 260 limit; run cost 2*24+7*3=69). probe-blue A3-A2-B2-B1-C1-D1-E1-E2 (edges E06,E05,E11,E10,E17,E24,E30; length 27, 4 bends, effort 3*(62+12)=222 against the 355 limit; run cost 3*27+5*4=101). Both runs use at most 9 edges (6 and 7). All forward edges are traveled a to b.

Keepout: the only active keepout is fixture-footprint at x 8.25-8.75, y 1.75-2.25. It bars E21 (C3-D3), whose centerline at y=2 crosses it. The R1 fixture location is no longer active, so E10 is allowed again, and probe-blue uses it.

Capacity: combined load is 5 (2+3), so a shared edge needs capacity of at least 5. The runs share only E05 (A2-B2, forward, capacity 6, load 5), which is within capacity. The other shared node, B2, is used without sharing an edge.

Cost: distinct-edge installation is 258 (red) + 278 (blue additions) = 536, with E05 counted once. Run charges are 69+101=170. Total is 706 credits. This is the minimum found by the independent recomputation, so no tie-break was needed.
