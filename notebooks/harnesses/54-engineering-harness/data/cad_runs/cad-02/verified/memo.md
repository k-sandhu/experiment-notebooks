```json
{
  "revision": "R2",
  "option": "V45",
  "decision": "select_option",
  "metrics": {
    "total_length": 68,
    "total_bends": 4,
    "loss_index": 0.3472368421,
    "installed_cost": 207.4
  },
  "withdraw_previous_option": true
}
```

Release cad-02-R2 (layout-R2.csv, worksheet-R2.json, assemblies.csv). The change order moves the fixture-pad keepout to x 7.2-8.8, y 26.2-27.8 and tightens the loss limit to 0.58. R1 option L21 is withdrawn and replaced by V45. L21 and U57 are disqualified because their coil-west horizontal at y=27 crosses the closed keepout. B56, F59, H62, P33 and W58 fail the 0.58 limit because their capacities are too low. Their worst indices are about 1.30 (B56), 0.84 (F59), 1.03 (H62), 0.69 (P33) and 1.52 (W58). K12, N60, R61, T63 and V45 pass both checks, and V45 has the lowest cost. V45 coil-west has length 34, 2 bends and index 36.4/152 = 0.239474. V45 coil-east has length 34, 2 bends and index 36.4*1.45/152 = 0.347237. The maximum is 0.347237, within the 0.58 limit. Total length is 68 cm and total bends are 4. Cost is 68*2.8 + 4*2.0 + 9 = 207.4 credits. The other passing assemblies cost 237.2 (T63), 237.6 (K12), 243.8 (N60) and 253 (R61).
