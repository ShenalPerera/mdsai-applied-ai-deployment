# Assessment evidence matrix

Record actual run links and evidence only after each criterion is verified.
Source code and local mocks are not equivalent to demonstrated cloud execution.

| Criterion | Marks | Evidence | Current status |
|---|---:|---|---|
| Automated cloud ML pipeline | 10 | [DAG](../infra/pipeline_definition.py) and successful execution | Verified: v2 pipeline succeeded |
| Evaluation gate and local failure test | 10 | Actual evaluation JSON, passing registry branch and real local random-head rejection | Verified: [v2 report](../evidence/cloud-evaluation-v2.json) and local negative control; v2 gate true |
| Registry versioning and approval | 10 | Package ARN, evaluation link, explicit approval | Verified: v1 and v2 created, v2 Approved |
| Separate CI/CD deployment | 10 | [CD workflow](../.github/workflows/deploy-approved.yml) and successful exact version deployment | Verified: v2 CD attempt 2 succeeded |
| Authenticated inference and model verification | 7 | Signed inference, linked deployed model/config/package and returned checkpoint hash | Verified: exact v2 package and checkpoint, signed inference |
| Rollback strategy and verification | 3 | [Rollback procedure](../infra/RELEASE.md) | Documented; live rollback not required |
| Managed FM integration | 10 | Actual guarded Bedrock application call | Verified: live guarded call |
| Output validation | 8 | Schema, allowed actions, malformed and truncated response tests | Verified: simulated invalid output safely rejected |
| Sensitive data and PII handling | 8 | Fabricated PII and inspected allowlisted request | Verified: fabricated context excluded by allowlisted request |
| Safety and guardrails | 8 | Versioned managed guardrail, intervention/invalid output and fallback | Verified: live fabricated PII intervention |
| Dependency failure handling | 6 | Injected timeout/failure with safe fallback; ML failure stops FM | Verified: simulated timeout and safe fallback |
| Architecture diagram | 3 | [Architecture](architecture.md) | Written |
| Repository, config and instructions | 3 | [README](../README.md), [decision note](technical-decision-note.md), reproducible fixtures | Written and cloud execution verified |
| Demonstration and evidence | 4 | Video ≤5 min plus evidence links | Pending |
| **Total** | **100** | | |

[Verified deployment and application evidence](../evidence/deployment-demo-2026-12-31.md) and [evaluation evidence](../evidence/pipeline-guardrail-2026-12-31.md).

Proposed video: briefly show native pipeline gate and approved registry, then
separate CD run and authenticated versioned inference; execute the CLI with
successful managed FM guidance and show one failure or safety scenario.
Upload evidence outside video for any remaining criteria.
