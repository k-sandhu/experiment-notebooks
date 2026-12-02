```json
{
  "revision": "R2",
  "option": "A0-B0-C0-D0-D1-E1-E2/A2-B2-C2-C1-C0-D0-D1-E1",
  "decision": "select_option",
  "metrics": {
    "total_length": 50.0,
    "total_bends": 7.0,
    "first_effort": 136.0,
    "second_effort": 225.0,
    "shared_edges": 3.0,
    "installed_cost": 619.0
  },
  "withdraw_previous_option": true
}
```

Withdraw the previously issued R1 option and issue this R2 option under release cad-net-01-R2, using panel-R2.csv, rules-R2.json, and edges.csv. The routes reach their revised terminals using permitted directions, avoid the active fixture keepout, do not repeat nodes, and remain within the nine-edge limit. Their three shared edges each carry combined load 5 against capacity 6; all other used edges also have sufficient capacity. Amber effort is 136.000 against a limit of 260, and teal effort is 225.000 against a limit of 355. The combined length is 50.0000 cm with 7.00000 bends. The minimum combined installed cost is 619.000 demonstration credits, counting installation of each shared edge once.
