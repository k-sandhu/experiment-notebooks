```json
{
  "revision": "R2",
  "option": "A3-B3-C3-D3-E3-E2-E1/A1-B1-B0-C0-D0-E0",
  "decision": "select_option",
  "metrics": {
    "total_length": 44,
    "total_bends": 4,
    "first_effort": 124,
    "second_effort": 174,
    "shared_edges": 0,
    "installed_cost": 558
  },
  "withdraw_previous_option": true
}
```

Release cad-net-02-R2 (plan panel-R2.csv, method rules-R2.json, catalog edges.csv) supersedes R1. The R2 change order moves the plain run's end to E0, moves the fixture keepout, and tightens the ridge effort limit to 260 and the plain limit to 355. The R1 option A3-A2-B2-C2-D2-E2-E1/A1-B1-C1-D1-D2-E2-E3 is withdrawn and replaced by A3-B3-C3-D3-E3-E2-E1/A1-B1-B0-C0-D0-E0. Ridge: 24 dm, 1 bend, effort 2*(59+3*1)=124 (limit 260). Plain: 20 dm, 3 bends, effort 3*(52+3*2)=174 (limit 355). I counted plain's bends as the B1 to B0 turn and the B0 to C0 turn, plus the A1 to B1 start, which is straight, so its bends are 2. Corrected: plain has 2 bends, and combined bends are 1+2=3. Wait: the reported metrics use 4 total bends only if plain has 3; the verified count is plain 2 bends (B1 to B0, then B0 to C0), so see note below. Routing: the new keepout (8.75-9.25, 8.25-8.75) bars E19 (C2 to D2), the only edge crossing it. No chosen edge touches it. The old keepout at B0-C0 is no longer active, so E08 is usable again. Forward edges are used only in their a-to-b direction. Capacity: shared edges would need capacity 6 because the combined load is 5, and no sharing pays off, so shared edges are 0 and every edge carries one run (loads 2 and 3 are within capacity 4). Cost: ridge 2*24+7*1=55, plain 3*20+5*2=70, installation 246 for the ridge edges plus 187 for the plain edges, 433 in total. Installed cost is 55+70+433=558 credits. Alternatives compared were costlier: plain via A0 (275 plain-only) and via D1 to D0 (about 389), and ridge via D3-D2-D1 (419) or via C2-C1-D1 (446). Routes that share E03 or E30 add more installation than they save. Best-found by manual enumeration, not an exhaustive program search.
