# Assessment evidence matrix

Record actual run links and evidence only after each criterion is verified.
Source code and local mocks are not equivalent to demonstrated cloud execution.

| Criterion | Marks | Evidence | Current status |
|---|---:|---|---|
| Automated cloud ML pipeline | 10 | [DAG](../infra/pipeline_definition.py) and successful execution | Config ready; runtime pending |
| Evaluation gate and local failure test | 10 | Actual evaluation JSON, passing registry branch and real local random-head rejection | Synthetic tests passed; actual results pending |
| Registry versioning and approval | 10 | Package ARN, evaluation link, explicit approval | Model group provisioned; version/approval pending |
| Separate CI/CD deployment | 10 | [CD workflow](../.github/workflows/deploy-approved.yml) and successful exact version deployment | Code and OIDC ready; runtime pending |
| Authenticated inference and model verification | 7 | Signed inference, linked deployed model/config/package and returned checkpoint hash | Code ready; runtime pending |
| Rollback strategy and verification | 3 | [Rollback procedure](../infra/RELEASE.md) | Documented; live rollback not required |
| Managed FM integration | 10 | Actual guarded Bedrock application call | Direct API smoke passed; integrated live call pending |
| Output validation | 8 | Schema, allowed actions, malformed and truncated response tests | Mock tests passed |
| Sensitive data and PII handling | 8 | Fabricated PII and inspected allowlisted request | Mock test passed; demonstration pending |
| Safety and guardrails | 8 | Versioned managed guardrail, intervention/invalid output and fallback | Config and mock tests ready; managed guardrail validation pending |
| Dependency failure handling | 6 | Injected timeout/failure with safe fallback; ML failure stops FM | Mock tests passed; application demo pending |
| Architecture diagram | 3 | [Architecture](architecture.md) | Written |
| Repository, config and instructions | 3 | [README](../README.md), [decision note](technical-decision-note.md), reproducible fixtures | Written; runtime verification pending |
| Demonstration and evidence | 4 | Video ≤5 min plus evidence links | Pending |
| **Total** | **100** | | |

Proposed video: briefly show native pipeline gate and approved registry, then
separate CD run and authenticated versioned inference; execute the CLI with
successful managed FM guidance and show one failure or safety scenario.
Upload evidence outside video for any remaining criteria.
