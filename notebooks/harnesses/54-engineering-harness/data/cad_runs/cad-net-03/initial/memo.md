```json
{
  "revision": "R1",
  "option": "A1-A2-B2-B3-C3-D3-E3/A3-B3-C3-C2-D2-E2-E1",
  "decision": "select_option",
  "metrics": {
    "total_length": 48,
    "total_bends": 6,
    "first_effort": 172,
    "second_effort": 153,
    "shared_edges": 1,
    "installed_cost": 701
  },
  "withdraw_previous_option": false
}
```

Release cad-net-03-R1 (R1) governs. Sources: plan panel-R1.csv, method rules-R1.json, catalog edges.csv. Decision: select_option. Metrics: total_length 48 cm, total_bends 6, first_effort (probe-red) 172, second_effort (probe-blue) 153, shared_edges 1, installed_cost 701 credits. Nothing was issued before, so no withdrawal.

Routes: probe-red A1-A2-B2-B3-C3-D3-E3 (edges E04,E05,E13,E14,E21,E28; length 24, 3 bends, effort 2*(77+9)=172 against the 290 limit; run cost 2*24+7*3=69). probe-blue A3-B3-C3-C2-D2-E2-E1 (edges E07,E14,E20,E19,E26,E30; length 24, 3 bends, effort 3*(42+9)=153 against the 400 limit; run cost 3*24+5*3=87). Both use 6 edges, under the max of 9. All forward edges are traveled a to b.

Keepout: the only keepout, fixture-footprint, is active and bars E10 (B1-C1), whose centerline passes through it. No other edge touches it.

Capacity: combined load is 5 (2+3). Any shared edge needs capacity of at least 5, so capacity-4 edges cannot be shared. That rules out two runs both crossing from column B to C on E12 (cap 4). The only B-to-C crossings are E08, E12 and E14, and E10 is barred. The two runs share E14 (cap 6, both forward B3 to C3, load 5), which is the single shared edge.

Cost: installation is counted once per distinct edge. Red edges cost 325. Blue adds 220 for E07, E20, E19, E26 and E30. Installation is 545, run charges are 69+87=156, and the total is 701. The closest alternatives cost more: 707 with blue crossing on E12 and 713 with red crossing on E12 and blue on E14. No tie occurred, so the alphabetical tie-break was not used.
