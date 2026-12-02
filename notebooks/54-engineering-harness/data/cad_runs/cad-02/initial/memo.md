```json
{
  "revision": "R1",
  "option": "L21",
  "decision": "select_option",
  "metrics": {
    "total_length": 66,
    "total_bends": 4,
    "loss_index": 0.277111,
    "installed_cost": 143
  },
  "withdraw_previous_option": false
}
```

Release cad-02-R1 (layout-R1.csv, worksheet-R1.json, assemblies.csv). Selected assembly L21. B56, H62 and V45 are disqualified because the coil-west horizontal at y=15 crosses the closed fixture-pad keepout (x 7.2-8.8, y 14.2-15.8). W58 fails the loss limit of 1.25 (east index about 2.03). Among the remaining passing assemblies L21 has the lowest cost, 143 credits, against P33 at 172.4, F59 at 183 and U57 at 175.4. L21 coil-west has length 34, 2 bends and index 0.202222. coil-east has length 32, 2 bends and index 0.277111. The maximum is 0.277111, within the 1.25 limit. Total length is 66 cm, total bends are 4, and cost is 66*2.0 + 4*1.0 + 7 = 143. No earlier option was issued, so nothing is withdrawn.
