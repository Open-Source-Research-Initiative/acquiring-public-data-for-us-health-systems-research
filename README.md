# Acquiring Public Data for U.S. Health-Systems Research

An OSRI feasibility study of software that acquires public U.S. health data and the evidence needed to verify its outputs.

- **Human lead** Cole Lyons / [@ajhcs](https://github.com/ajhcs)
- **Research-directory ID** [OSRI-0002](https://open-source-research-initiative.github.io/research/osri-0002/)
- **Public evidence stage** Bounded acquisition results for review. Pennsylvania payment study in protocol development.
- **Areas** Healthcare, Informatics, Engineering

We ask whether publicly inspectable acquisition workflows obtain their intended source release or current snapshot, and whether selected source facts are preserved in their outputs. Execution, source verification, reproduction of previous outputs, and suitability for a research question are separate claims.

The initial scope covers non-patient-level public U.S. data, including provider/facility records, finances, prices, utilization, quality and population aggregates. Patient-level records are excluded. Portals, standards and validators are supporting resources rather than interchangeable acquisition systems.

## Current work

The [November 30 research checkpoint](research/checkpoints/2026-11-30/README.md) records the bounded feasibility findings, the ten-workflow acquisition results, and the draft design for the first Pennsylvania paper. Independent human scientific review is pending.

- [Pennsylvania Rural Health Transformation](research/pa-rht/README.md) asks whether public records can verify that the state or an authorized intermediary paid for a named project. Start with the Cameron accounting gap, v0.5 protocol review, or the timed manual comparison roles. The 179-project audit and held-out comparison remain closed.
- [Acquisition comparison](research/checkpoints/2026-11-30/acquisition-comparison.md) reports the separately authorized ten-workflow procedure. Two primary cases had verified acquisition. Later diagnostics address specific reference and source problems.
- [Contributor screening](research/screening/README.md) holds the 33-lead packet awaiting its own PI decision. Three separate leads are available for screening. The original [eight-case pilot](research/pilot-findings/README.md) and [separate diagnostics](research/pilot-findings/diagnostics-06-07.md) preserve the earlier findings.
- [Research log](research/README.md), [original protocol](protocol.md), [admission](governance/admission.md), [contribution assessment](research/contribution/ASSESSMENT.md), [contributions](contributions.md), and [data and sharing policy](data/README.md).

See [open issues](https://github.com/Open-Source-Research-Initiative/acquiring-public-data-for-us-health-systems-research/issues) to claim a bounded task or suggest a source correction.

## Standards and reuse

This feasibility project follows [OSRI-0.1.0 at commit 8c39a0a](https://github.com/Open-Source-Research-Initiative/osri/blob/8c39a0a36c0e962060659b1d51f666c367f9464a/governance/contribution-standards.md). The lead remains responsible for scientific decisions. Agent checks are not independent human reviews. USHSO motivated the work; team-authored workflows are excluded from the proposed primary evaluation.

Original text/data documentation uses CC BY 4.0 and original code uses MIT as specified in [LICENSE.md](LICENSE.md); third-party source and data terms remain separate. No patient records or secret credentials belong here. Publication of this feasibility repository is not peer review or acceptance of scientific conclusions.
