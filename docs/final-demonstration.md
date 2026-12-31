# Final demonstration and submission checklist

**Video:** Applied_AI_Deployment_Final.mp4 (to be submitted separately via the course submission mechanism; not stored in Git). Duration 4:45.248, 1920 × 1080, 30 fps; 35,432,670 bytes. Final export SHA-256: `91a597d31d8defe401745a93e1eab92f713cf7cbc6d319bf4a955afe9b94b8c6`. Final file was checked for decodability, duration and sampled visual evidence. Submission itself has not been confirmed.

| Video time (approx.) | Demonstrated topic | Supporting evidence |
|---|---|---|
| 0:00–0:26 | Use case and reused model | [Provenance](provenance.md) |
| 0:26–1:06 | Architecture, release and inference paths | [Architecture](architecture.md), [infrastructure](../infra/README.md) |
| 1:06–1:59 | Cloud evaluation, three thresholds, local degraded candidate rejection | [Release run](https://github.com/ShenalPerera/mdsai-applied-ai-deployment/actions/runs/52926195659), [v2 metrics](../evidence/cloud-evaluation-v2.json), [negative control](../evidence/local-negative-control.json), [pipeline](../infra/pipeline_definition.py) |
| 1:59–2:40 | Manual approval, separate CD, InService endpoint and rollback strategy | [Deployment run](https://github.com/ShenalPerera/mdsai-applied-ai-deployment/actions/runs/52927334755), [deployment evidence](../evidence/deployment-demo-2026-12-31.md), [rollback procedure](../infra/RELEASE.md) |
| 2:40–3:26 | Authenticated synthetic inference, allowlisted Bedrock input, live validated action and fixed guidance | [Application instructions](../src/app/README.md), [live results](../evidence/deployment-demo-2026-12-31.md) |
| 3:26–4:16 | Simulated invalid output and provider failure; live fabricated-PII guardrail intervention | [Safety tests](../tests/test_advice.py), [live and simulated evidence](../evidence/deployment-demo-2026-12-31.md) |
| 4:16–4:45 | Summary and repository | [Evidence matrix](evidence-matrix.md), [technical decision note](technical-decision-note.md) |

## Limitations

The 213-image regression set is a label-supplemented reuse of capstone validation data, not independent testing. Previous privacy screening is student-reported, not a fresh review. Simulated provider faults are not real service outages. The guardrail probe uses fabricated PII. Version 1 did not host successfully and is not a rollback target. Rollback is a documented procedure, not an executed test. The video demonstrates a working prototype, not validated accessibility outcomes.

## Before submission

- Confirm the proposal submission status in the course system; the [proposal](proposal.md) is available here.
- Ensure the assessor can access this private repository, including Actions run evidence. Do not publish private data, credentials or artifacts.
- Submit the repository link and final video as instructed by the course; verify that the uploaded video opens and is under five minutes.
- Retain evidence and [clean up the provisioned endpoint and resources](../infra/RELEASE.md) after evidence capture; confirm any remaining charges. Do not assume resources have been deleted.
- Follow the course rules for attribution and disclosure; see [source provenance](provenance.md).
