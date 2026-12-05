```json
{
  "revision": "R2",
  "option": "A1-B1-C1-D1-E1-E2-E3/A3-A2-B2-C2-D2-E2",
  "decision": "select_option",
  "metrics": {
    "total_length": 45,
    "total_bends": 2,
    "first_effort": 116,
    "second_effort": 138,
    "shared_edges": 0,
    "installed_cost": 741
  },
  "withdraw_previous_option": true
}
```

Release cad-net-03-R2 (R2) governs, per release.json. Sources: plan panel-R2.csv, method rules-R2.json, catalog edges.csv. Decision: select_option. Metrics: total_length 45 cm, total_bends 2, first_effort (probe-red) 116, second_effort (probe-blue) 138, shared_edges 0, installed_cost 741 credits.

Withdrawal: the R1 option A1-A2-B2-B3-C3-D3-E3/A3-B3-C3-C2-D2-E2-E1 was issued earlier and is withdrawn. The change order moved the fixture keepout, moved probe-blue's end from E1 to E2, and tightened the effort limits to 260 (red) and 355 (blue). The R1 design is invalid under R2 because its red route uses E21 (C3-D3), which the new keepout bars, and because its blue route ends at E1.

Routes: probe-red A1-B1-C1-D1-E1-E2-E3 uses E03, E10, E17, E24, E30 and E31. Its length is 24 and it has 1 bend. Its effort is 2*(55+3)=116 against the 260 limit. Its run cost is 2*24+7*1=55. probe-blue A3-A2-B2-C2-D2-E2 uses E06, E05, E12, E19 and E26. Its length is 21 and it has 1 bend. Its effort is 3*(43+3)=138 against the 355 limit. Its run cost is 3*21+5*1=68. Both runs use at most 6 edges, under the max of 9. All forward edges are traveled a to b.

Keepout: the only keepout, fixture-footprint (8.25,1.75)-(8.75,2.25), is active. It bars E21 (C3-D3), whose centerline at y=2 passes through it. No other edge touches it. That leaves only E15, E17 and E19 as crossings from column C to column D.

Capacity: combined load is 5 (2+3). A shared edge therefore needs capacity of at least 5. E12 and E19 have capacity 4, so the two runs cannot share them. The chosen routes use different C-to-D crossings (red on E17, blue on E19) and share no edge, so every edge carries at most its own run's load, which is within capacity.

Cost: installation is 355 for red and 263 for blue, 618 in total, because no edge is shared. Run charges are 55+68=123. The combined cost is 741. The closest alternatives I found were 749, where red detours through E04, E05 and E11 and shares E05, and 756, where red takes E19 and blue takes E17. Both cost more. No tie occurred, so the alphabetical tie-break was not used.
