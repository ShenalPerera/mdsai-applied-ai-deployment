# Source provenance and reuse plan

Planning record only; no external implementation code has yet been copied into this repository.

| Source | Snapshot | Intended reuse |
|---|---|---|
| [Capstone — Actionable Image Quality Assessment for Assistive Photography](https://github.com/ShenalPerera/mdsai-capstone-2026) | `e407c2c14b384bc1f8fc1cd091a32387883f3633` (main observed at bootstrap) | EfficientNet-B0 checkpoint, inference preprocessing, quality codes, metrics, deterministic feedback |
| [SageMaker workshop](https://github.com/rav94/sagemaker-ai-signal-to-action-workshop) | Uploaded ZIP identified by `5454c52523bef9d89b21fedf38b1a65a1022b791` | Native pipeline, registration gate, infrastructure and approved deployment workflow |
| [Bedrock workshop](https://github.com/rav94/ai-signal-insight-action-workshop) | Uploaded ZIP identified by `74b0a0ea2fac41946e98e33c103652656b427cb9` | Converse adapter, validation patterns, guardrail configuration and failure testing |

Both workshop archives contain MIT licences; preserve their copyright and permission notices alongside any reused substantial code. Record individual reused/modified paths and distinguish reused capstone and workshop material from new deployment work. Obtain any required coursework reuse confirmation.

Dataset attribution to retain: VizWiz-QualityIssues — Chiu, T.-Y., Zhao, Y., Gurari, D., “Assessing Image Quality Issues for Real-World Problems”, CVPR 2020. The capstone README identifies CC BY 4.0; confirm dataset terms and approved use before transfer, and document privacy screening. Store manifests or download/setup instructions, not raw images in this repository.

Checkpoint: capstone README links a separate approximately 16 MB `best.pt` file. Download/verify the trusted artifact and record SHA-256 before packaging; it has not been retrieved or verified for this assignment.
