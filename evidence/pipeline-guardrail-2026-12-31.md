# Pipeline and guardrail evidence — 2026-12-31

[GitHub Actions release run](https://github.com/ShenalPerera/mdsai-applied-ai-deployment/actions/runs/52922505086), attempt 2, succeeded. The first attempt evaluated successfully and gate returned True, but registration failed due to missing scoped CreateModelPackageGroup permission. The workload stack was updated and the retry completed using the same image digest and artifacts.

- Successful native execution ID: `ta3eq55cxs82`.
- EvaluateExistingModel: Succeeded; EvaluationGate: Succeeded, Outcome True; RegisterCandidate: Succeeded.
- Registered package group/version: assistive-photo-quality/1.
- CloudShell listing showed version 1 Completed and PendingManualApproval. Approval and CD are separate actions.
- [Cloud evaluation JSON](cloud-evaluation-v1.json) copied from the actual S3 report output; [local negative control](local-negative-control.json) copied from the actual Colab output. Both fixed checkpoint and manifest hashes match. These metrics are label-supplemented regression results, not independent generalization.
- Reported managed Guardrail stack assistive-photo-safety deployed successfully. A live `aws bedrock-runtime apply-guardrail` test with source OUTPUT and a fabricated email address at example.com returned `GUARDRAIL_INTERVENED`. This is live managed guardrail evidence, not evidence of the still-pending integrated FM call.

## Approval and hosting compatibility

- The operator manually approved model package version 1 and verified `ModelApprovalStatus = Approved` in CloudShell.
- [Deployment run](https://github.com/ShenalPerera/mdsai-applied-ai-deployment/actions/runs/52925331950) failed during CreateModel because SageMaker hosting rejected the image's OCI index manifest (`application/vnd.oci.image.index.v1+json`). No endpoint was created by this run.
- The release workflow now exports a single-platform Docker schema 2 image manifest without provenance/SBOM attestations and checks the manifest type before evaluating/registering it. A fresh release evaluation and approval are required for the corrected image; version 1 is retained as historical evidence. The corrected deployment was subsequently verified in [version 2 deployment evidence](deployment-demo-2026-12-31.md).
