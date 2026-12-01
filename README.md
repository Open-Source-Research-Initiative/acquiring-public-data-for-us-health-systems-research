# Acquiring Public Data for U.S. Health-Systems Research

An OSRI feasibility study of software that acquires public U.S. health data and the evidence needed to verify its outputs.

- **Human lead** Cole Lyons / [@ajhcs](https://github.com/ajhcs)
- **Research-directory ID** [OSRI-0002](https://open-source-research-initiative.github.io/research/osri-0002/)
- **Public evidence stage** Bounded acquisition results for review. The first paper studies Pennsylvania project payments under draft protocol v0.6.
- **Areas** Healthcare, Informatics, Engineering

We ask whether publicly inspectable acquisition workflows obtain their intended source release or current snapshot, and whether selected source facts are preserved in their outputs. Execution, source verification, reproduction of previous outputs, and suitability for a research question are separate claims.

The initial scope covers non-patient-level public U.S. data, including provider/facility records, finances, prices, utilization, quality and population aggregates. Patient-level records are excluded. Portals, standards and validators are supporting resources rather than interchangeable acquisition systems.

## Current work

The first paper asks what Pennsylvania’s program financial reports can establish about payment for 179 named rural health projects at two dates, and which conclusions change after checking other public records for the same period. The selected venue is *The Journal of Rural Health*, Original Article, standard subscription route, with a June 2027 submission target. Independent human scientific review is pending. [Draft protocol v0.6](research/pa-rht/protocol-v0.6.md) · [Why the paper matters and submission guidance](writing/README.md)

- [Pennsylvania Rural Health Transformation](research/pa-rht/README.md) has open tasks for the Cameron accounting link, independent protocol review and a timed manual dry run. Start with the [annual return and its financial definitions](research/pa-rht/reporting-evidence.md). The 179-project audit and 48-project held-out comparison remain closed.
- The [November 30 checkpoint](research/checkpoints/2026-11-30/README.md) preserves the bounded feasibility finding and the preceding draft. [Acquisition comparison](research/checkpoints/2026-11-30/acquisition-comparison.md) reports the separately authorized ten-workflow procedure. Two primary cases had verified acquisition. Later diagnostics address specific reference and source problems.
- [Contributor screening](research/screening/README.md) holds the 33-lead packet awaiting its own PI decision. Three separate leads are available for screening. The original [eight-case pilot](research/pilot-findings/README.md) and [separate diagnostics](research/pilot-findings/diagnostics-06-07.md) preserve the earlier findings.
- [Research log](research/README.md), [original protocol](protocol.md), [admission](governance/admission.md), [contribution assessment](research/contribution/ASSESSMENT.md), [contributions](contributions.md), and [data and sharing policy](data/README.md).

See [open issues](https://github.com/Open-Source-Research-Initiative/acquiring-public-data-for-us-health-systems-research/issues) to claim a bounded task or suggest a source correction.

## Standards and reuse

This feasibility project follows [OSRI-0.1.0 at commit 8c39a0a](https://github.com/Open-Source-Research-Initiative/osri/blob/8c39a0a36c0e962060659b1d51f666c367f9464a/governance/contribution-standards.md). The lead remains responsible for scientific decisions. Agent checks are not independent human reviews. USHSO motivated the work; team-authored workflows are excluded from the proposed primary evaluation.

Original text/data documentation uses CC BY 4.0 and original code uses MIT as specified in [LICENSE.md](LICENSE.md); third-party source and data terms remain separate. No patient records or secret credentials belong here. Publication of this feasibility repository is not peer review or acceptance of scientific conclusions.
