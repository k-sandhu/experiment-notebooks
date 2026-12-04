# Engineering harness versions

Each version tag pins the code, notebook, original inputs, request cache, and output files at that revision. Run the replay commands in the README at the selected tag. Results use the scorer and settings pinned by that tag.

| Version | Experiment | What happened |
|---|---|---|
| [v0.1.0](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.1.0/notebooks/54-engineering-harness) | Five-phase pilot | Grader fixtures passed. All nine model packages passed, so the pilot did not separate the methods. |
| [v0.2.0](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.2.0/notebooks/54-engineering-harness) | Matched development and signed-release stress tests | One direct reply was unreadable despite a correct calculation. Both challenge reviews repaired all six seeded faults. |
| [v0.2.1](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.2.1/notebooks/54-engineering-harness) | First renderer | Added a worked design and revision schematic. |
| [v0.3.0](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.3.0/notebooks/54-engineering-harness) | Schema-validated mid-job revisions | Both reviews passed eight of eight component cases. Verification recovered one of four assembly packages by restoring an omitted eligible alternative. |
| [v0.3.1](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.3.1/notebooks/54-engineering-harness) | Submission renderer correction | Shows the submitted cantilever as fixed at one end, with the exact selected component IDs. |
| [v0.4.0](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.4.0/notebooks/54-engineering-harness) | Native DXF, calculation, and memo | Both reviews passed the six prescribed cases. Plain review passed zero of three networks and verification passed all three. The excluded DXF unit trial stays in the cache. |
| [v0.5.0](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.5.0/notebooks/54-engineering-harness) | Haiku controls | Haiku 5.5 improved from six to seven of nine. Haiku 4.5 improved from four to nine. The solver-only control passed nine of nine. |
| [v0.6.0](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.6.0/notebooks/54-engineering-harness) | First Terra and Luna CLI adapter | The app-bundled Codex CLI and ChatGPT authentication rejected both requested IDs. Four cached preflight calls produced no scored artifacts. |
| [v0.6.1](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.6.1/notebooks/54-engineering-harness) | Paired Terra and Luna, newer Codex CLI | GPT-6.1 Terra went from 8/9 to 9/9. GPT-6 Luna went from 0/9 to 9/9. |
| [v0.7.0](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.7.0/notebooks/54-engineering-harness) | Typed source intake and solver-owned deliverables | Terra 4/4 direct to 4/4 compiled. Luna 2/4 direct to 4/4 compiled. Eight wrong-release controls still compiled. |
| [v0.7.1](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.7.1/notebooks/54-engineering-harness) | Fail-closed approval marker for R2 | Blocked all eight draft or outdated transmittal controls. All approved controls and measured scores were unchanged. Four stale attachments still compiled under an approved transmittal. |
| [v0.8.0](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.8.0/notebooks/54-engineering-harness) | 3-route, 2-mode planning and attachment-scope binding | Terra passed 3/4 direct and 4/4 with the scope-bound solver. Luna passed 1/4 direct and 4/4 with the scope-bound solver. Blocked 20/20 seeded wrong scopes. |
| [v0.9.0](https://github.com/k-sandhu/experiment-notebooks/tree/engineering-harness/v0.9.0/notebooks/54-engineering-harness) | Five public change-order packets without an issuer register | Terra 3/5 direct and 3/5 with the harness. Luna 0/5 direct and 0/5 with the harness. All five Luna worksheets were blocked for invalid source operands. |

## Recording a change

1. Record the comparison, case list, output contract, model pins, and limits in [the protocol](data/PROTOCOL.md) before collecting results.
2. Keep responses keyed by the complete request, including its protocol and backend. Preserve superseded failures and document which runs are used in the report.
3. Commit the implementation, data, and replayed notebook together. Create a new annotated tag in the engineering-harness namespace and add it to this table. Keep previous tags unchanged.
