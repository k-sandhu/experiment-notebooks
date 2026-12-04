```json
{
  "revision": "R1",
  "option": "A0-B0-B1-C1-C2-C3-D3-E3-E2/A2-A1-B1-C1-C0-D0-E0",
  "decision": "select_option",
  "metrics": {
    "total_length": 56,
    "total_bends": 8,
    "first_effort": 178,
    "second_effort": 216,
    "shared_edges": 1,
    "installed_cost": 583
  },
  "withdraw_previous_option": false
}
```

Issued under release cad-net-01-R1 using plan panel-R1.csv, method rules-R1.json and catalog edges.csv. Selected option: amber A0-B0-B1-C1-C2-C3-D3-E3-E2 / teal A2-A1-B1-C1-C0-D0-E0. Decision: select_option; no earlier option was issued, so nothing is withdrawn. Metrics: total_length 56 cm (amber 33, teal 23); total_bends 8 (amber 5, teal 3); first_effort (amber) 178 vs max 290; second_effort (teal) 216 vs max 400; shared_edges 1; installed_cost 583 credits. Cost breakdown: amber run 2*33+7*5=101, teal run 3*23+5*3=84, installation of the 13 distinct edges 398 (amber 240 plus teal-only 158). Keepout: the active fixture-footprint rectangle (6.75,13.75)-(7.25,14.25) bars E14 (B3-C3, y=14), so row 3 can only be reached through C2-C3 and entered at C3. Routing: amber uses that row-3 detour (E20, E21, E28, E31) because it avoids the expensive D2 links (E19 109 and E26 108). It costs 10 cm extra length and 4 extra bends, but saves 122 in installation. Capacity: the only shared edge is E10 (B1-C1), with combined load 2+3=5 within capacity 6. The cap-4 edges E12, E18, E09, E16, E22 and the rest are each used by one run, so they carry at most 3. This is also why teal cannot take its cheapest standalone route through E12/E18 (install 151): amber needs C2 and both of those edges have capacity 4, so 5 would exceed it. Teal instead goes A2-A1-B1 and shares E10 with amber, which is the lowest-cost feasible pairing found. The nearest alternative, amber via row 1 plus teal's standalone route, costs 611. All forward edges are traveled a to b, no node repeats, and both runs use at most 9 edges (8 and 6).
