```json
{
  "revision": "R2",
  "option": "A0-B0-C0-D0-D1-E1-E2/A2-B2-C2-C1-C0-D0-D1-E1",
  "decision": "select_option",
  "metrics": {
    "total_length": 50,
    "total_bends": 7,
    "first_effort": 136,
    "second_effort": 225,
    "shared_edges": 3,
    "installed_cost": 619
  },
  "withdraw_previous_option": true
}
```

Issued under release cad-net-01-R2 using plan panel-R2.csv, method rules-R2.json and catalog edges.csv. This supersedes and withdraws the previously issued R1 option A0-B0-B1-C1-C2-C3-D3-E3-E2/A2-A1-B1-C1-C0-D0-E0, because the change order relocated teal's end to E1, moved the fixture and tightened effort limits (amber 260, teal 355). Selected: amber A0-B0-C0-D0-D1-E1-E2 / teal A2-B2-C2-C1-C0-D0-D1-E1. Metrics: total_length 50 cm (amber 23, teal 27); total_bends 7 (amber 3, teal 4); first_effort (amber) 136 vs max 260; second_effort (teal) 225 vs max 355; shared_edges 3; installed_cost 619 credits. Cost: amber 2*23+7*3=67, teal 3*27+5*4=101, installation of 10 distinct edges 451 (shared edges E15, E23, E24 counted once). Keepout: the active fixture-footprint (11.25,5.75)-(11.75,6.25) sits on y=6 between C1 and D1, barring E17 (C1-D1), so row 1 is crossed via D0-D1 (E23) instead. The old R1 keepout is no longer active. Capacity: shared edges E15, E23 and E24 are all capacity 6 and carry combined load 2+3=5, within limits; all other edges carry one run only (load at most 3, within capacity 4 or more). Routing: forward edges are traveled a to b only (E01, E05, E08, E12, E15, E24), no node repeats, and the runs use 6 and 7 edges, within max_edges 9. Sharing the D0-D1-E1 corridor avoids duplicate installation and the costly D2 links. I checked the selected design's feasibility and metrics by hand; optimality rests on the independent recomputation, which I did not re-enumerate here.
