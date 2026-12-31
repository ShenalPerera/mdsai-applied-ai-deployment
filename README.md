# Cloud-Native AI Deployment for Assistive Photography

Applied AI Deployment continuous assessment — MSc in Data Science and AI, University of Moratuwa.

This small prototype reuses the student's [assistive photography capstone](https://github.com/ShenalPerera/mdsai-capstone-2026) EfficientNet-B0 checkpoint. A SageMaker pipeline evaluates, gates and registers it; a separate GitHub Actions workflow deploys explicitly approved packages. The authenticated CLI calls the deployed model and uses managed Bedrock to prioritize safe corrective guidance.

## Status

- AWS identity stack deployed and both OIDC roles verified.
- Workload CloudFormation stack successfully deployed (student-reported).
- Evaluation export prepared in Colab (student-reported prior privacy approval), checksum-verified and uploaded with the checkpoint to S3 (student-provided logs).
- Model release, deployment, foundation-model client and guarded fallback code ready; 20 local tests passed.
- **Pending actual cloud pipeline run, registry approval, endpoint invocation, real negative-control evaluation, managed guardrail and integrated Bedrock demo.** Do not claim those until their evidence is recorded.

## Run

1. [Project proposal](docs/proposal.md) — confirm it has been submitted as required.
2. [AWS identity setup](infra/README.md), then [workload stack](infra/WORKLOAD.md).
3. [Release dataset preparation](scripts/RELEASE_DATA.md) and [training-free pipeline and CD execution](infra/RELEASE.md).
4. [Local negative-control evaluation](src/ml/README.md).
5. [Foundation model, guardrail and CLI demonstration](src/app/README.md).
6. Capture evidence and [delete the endpoint](infra/RELEASE.md) and other resources after assessment evidence has been captured.

## Evidence and design

- [Architecture diagram](docs/architecture.md)
- [Technical decision note](docs/technical-decision-note.md)
- [Assessment evidence matrix](docs/evidence-matrix.md)
- [Provenance, licenses and reused code](docs/provenance.md)
- [AWS preflight and direct Bedrock smoke test](evidence/aws-preflight-2026-12-31.md)
- [Successful GitHub OIDC smoke test](evidence/oidc-smoke-2026-12-31.md)
- [Workload stack](evidence/workload-stack-2026-12-31.md)
- [Dataset preparation](evidence/data-preparation-2026-12-31.md)
- [Input artifact upload](evidence/s3-upload-2026-12-31.md)
- [Local tests](evidence/local-tests-2026-12-31.md)

The capstone repository remains unchanged. Checkpoints, raw or identifying
dataset images, review records and credentials must not be committed.
