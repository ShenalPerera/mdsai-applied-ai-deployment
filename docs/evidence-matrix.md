# Assessment evidence matrix

AWS identity and synthetic Bedrock smoke-test evidence have been collected. Synthetic preprocessing and gate unit tests have passed; actual ML evaluation and application integration are pending. Mark a criterion complete only when its evidence is captured and verified. All test data containing PII must be fabricated; external evidence links must not expose secrets or personal data.

| Criterion | Marks | Planned evidence | Status |
|---|---:|---|---|
| Automated cloud ML pipeline | 10 | Pipeline config and successful execution graph/log | Planned |
| Evaluation-based registration gate and failure test | 10 | Measured evaluation JSON, passing registration and local underperforming-candidate rejection | Synthetic gate tests passed; real candidate test pending |
| Registry, versioning and approval | 10 | Versioned package ARN, evaluation link and manual approval status | Planned |
| Separate CI/CD deployment workflow | 10 | Workflow config and successful run for exact approved package | OIDC identity test passed; deployment workflow pending |
| Authenticated inference and deployed model verification | 7 | Authenticated prediction, model version comparison and unauthorised rejection | Planned |
| Rollback strategy and verification | 3 | Steps to restore prior approved version and verify health/model identity | Planned |
| Managed FM integration and relevance | 10 | Actual Bedrock invocation with safe accessible result | Synthetic invocation passed; application integration pending |
| Output validation | 8 | Schema rules, valid/invalid response tests | Planned |
| Sensitive data protection and PII handling | 8 | Fabricated PII fixture and proof that only allowlisted features reach Bedrock | Planned |
| Output safety and guardrails | 8 | Guardrail setup plus blocked/unsafe output and safe fallback | Planned |
| Safe dependency failure handling | 6 | Controlled timeout/unavailable provider test and fallback | Planned |
| Architecture diagram | 3 | Updated diagram matching deployed implementation | Draft only |
| Repository, configuration and execution instructions | 3 | Reproducible setup, source, configuration, provenance, synthetic fixtures | Draft only |
| Demonstration and supporting evidence | 4 | Video ≤5 minutes and supporting evidence links | Planned |
| **Total** | **100** | | |

Suggested demonstration: show automated pipeline/approval briefly, authenticated endpoint and returned release version, live Bedrock result, then one safety or failure-handling scenario. Link evidence outside the video for remaining rubric items.
