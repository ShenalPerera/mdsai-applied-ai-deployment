# Cloud-Native AI Deployment for Assistive Photography

Applied AI Deployment continuous assessment — MSc in Data Science and AI, University of Moratuwa.

## Purpose

Extend the existing [assistive photography capstone](https://github.com/ShenalPerera/mdsai-capstone-2026) into a small, secure cloud deployment prototype for blind and low-vision users. Reuse the fine-tuned EfficientNet-B0 checkpoint and image-quality logic; demonstrate an automated model release lifecycle, authenticated inference and safe managed foundation-model integration on AWS.

## Project status

**Planning and repository bootstrap only.** No model is deployed, no cloud resources have been provisioned, and no evaluation or safety tests have been run for this assignment.

- [Project proposal](docs/proposal.md) — draft for submission; approval/status not yet confirmed.
- [Architecture and implementation plan](docs/implementation-plan.md)
- [Assessment evidence matrix](docs/evidence-matrix.md)
- [Source provenance and reuse plan](docs/provenance.md)

## Planned repository layout

| Path | Purpose |
|---|---|
| `src/ml/` | Model preparation, evaluation and serving adapter |
| `src/app/` | Inference orchestration, privacy, Bedrock adapter and guarded fallback |
| `infra/` | Version-controlled cloud infrastructure and SageMaker pipeline |
| `tests/` | Local evaluation-gate, inference, privacy, schema and failure tests |
| `tests/fixtures/` | Synthetic, non-identifying test inputs |
| `.github/workflows/` | Separate CI and approved-model deployment workflows (to be added) |
| `docs/` | Proposal, architecture, technical decision note and evidence links |
| `evidence/` | Sanitised evidence index; no raw photos or secrets |

The capstone repository remains unchanged. Model checkpoints, downloaded datasets, credentials and unredacted logs must not be committed. See the plan for the AWS account and proposal prerequisites before provisioning resources.
