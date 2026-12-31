# Pipeline and guardrail evidence — 2026-12-31

[GitHub Actions release run](https://github.com/ShenalPerera/mdsai-applied-ai-deployment/actions/runs/52922505086), attempt 2, succeeded. The first attempt evaluated successfully and gate returned True, but registration failed due to missing scoped CreateModelPackageGroup permission. The student updated the workload stack and the retry completed using the same image digest and artifacts.

- Successful native execution ID: `ta3eq55cxs82`.
- EvaluateExistingModel: Succeeded; EvaluationGate: Succeeded, Outcome True; RegisterCandidate: Succeeded.
- Registered package group/version: assistive-photo-quality/1.
- Student's CloudShell listing showed version 1 Completed and PendingManualApproval. Approval and CD are separate actions.
- [Cloud evaluation JSON](cloud-evaluation-v1.json) copied from student's actual S3 report output; [local negative control](local-negative-control.json) copied from student's actual Colab output. Both fixed checkpoint and manifest hashes match. These metrics are label-supplemented regression results, not independent generalization.
- Student-reported managed Guardrail stack assistive-photo-safety deployed successfully. A live `aws bedrock-runtime apply-guardrail` test with source OUTPUT and a fabricated email address at example.com returned `GUARDRAIL_INTERVENED`. This is live managed guardrail evidence, not evidence of the still-pending integrated FM call.
