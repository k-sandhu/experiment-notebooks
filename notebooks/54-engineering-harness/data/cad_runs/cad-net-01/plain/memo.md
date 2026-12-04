```json
{
  "revision": "R2",
  "option": "A0-B0-B1-C1-C2-D2-E2/A2-B2-C2-D2-D1-E1",
  "decision": "select_option",
  "metrics": {
    "total_length": 42,
    "total_bends": 6,
    "first_effort": 158,
    "second_effort": 138,
    "shared_edges": 1,
    "installed_cost": 639
  },
  "withdraw_previous_option": true
}
```

Issued under release cad-net-01-R2 using plan panel-R2.csv, method rules-R2.json and catalog edges.csv. This replaces and withdraws the previously issued R1 option A0-B0-B1-C1-C2-C3-D3-E3-E2/A2-A1-B1-C1-C0-D0-E0, because the R2 change order relocates teal's end to E1, moves the fixture and tightens the effort limits. Selected option: amber A0-B0-B1-C1-C2-D2-E2 / teal A2-B2-C2-D2-D1-E1. Decision: select_option. Metrics: total_length 42 cm (amber 23, teal 19); total_bends 6 (amber 4, teal 2); first_effort (amber) 158 vs max 260; second_effort (teal) 138 vs max 355; shared_edges 1; installed_cost 639 credits. Cost breakdown: amber run 2*23+7*4=74, teal run 3*19+5*2=67, installation of 10 distinct edges 498 (E01 39, E09 15, E10 80, E18 11, E19 109, E26 108, E05 32, E12 15, E25 53, E24 36). Keepout: the only active keepout is the R2 fixture-footprint (11.25,5.75)-(11.75,6.25). It sits on y=6 between C1 and D1 and bars E17 (C1-D1). The old R1 keepout near C3/B3 is no longer active, so row 3 is not forced. Routing: both runs must cross to column D at row 2 or via row 0. Sharing E19 (C2-D2, capacity 6) lets amber and teal split the 109 installation, and the combined load of 5 fits within 6. Amber then takes E26 to E2 and teal takes E25 and E24 to E1. Amber's alternative via C3-D3-E3 (install 95 but 10 cm longer and one more bend) costs 14 more in total once E19 is shared, and I found no cheaper pairing. Capacity: amber and teal cannot both use the capacity-4 edges E12, E18 or E25 (2+3=5 > 4). Amber therefore reaches C2 via E10 and E18 while teal reaches C2 via E05 and E12. Each of the capacity-4 edges E09, E18, E12, E25 and E26 is used by one run only. Forward edges are all traveled a to b, no node repeats, and both runs use at most 9 edges (6 and 5). Both efforts are within their R2 limits. Lowest cost found: 639, versus 653 for the nearest alternative, which has amber on the C3 detour and teal on A2-B2-C2-D2-D1-E1 with no shared edge. The search was done by hand, not by an exhaustive program.
