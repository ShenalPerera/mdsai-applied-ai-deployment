# Source provenance and reuse plan

The ML inference-only model, raw decode/letterbox and output order have been adapted from the student's capstone; no workshop implementation code has yet been copied into this repository.

| Source | Snapshot | Intended reuse |
|---|---|---|
| [Capstone — Actionable Image Quality Assessment for Assistive Photography](https://github.com/ShenalPerera/mdsai-capstone-2026) | `e407c2c14b384bc1f8fc1cd091a32387883f3633` (main observed at bootstrap) | EfficientNet-B0 checkpoint, inference preprocessing, quality codes, metrics, deterministic feedback |
| [SageMaker workshop](https://github.com/rav94/sagemaker-ai-signal-to-action-workshop) | Uploaded ZIP identified by `5454c52523bef9d89b21fedf38b1a65a1022b791` | Native pipeline, registration gate, infrastructure and approved deployment workflow |
| [Bedrock workshop](https://github.com/rav94/ai-signal-insight-action-workshop) | Uploaded ZIP identified by `74b0a0ea2fac41946e98e33c103652656b427cb9` | Converse adapter, validation patterns, guardrail configuration and failure testing |

Both workshop archives contain MIT licences; preserve their copyright and permission notices alongside any reused substantial code. Record individual reused/modified paths and distinguish reused capstone and workshop material from new deployment work. Obtain any required coursework reuse confirmation.

Dataset attribution to retain: VizWiz-QualityIssues — Chiu, T.-Y., Zhao, Y., Gurari, D., “Assessing Image Quality Issues for Real-World Problems”, CVPR 2020. The capstone README identifies CC BY 4.0; confirm dataset terms and approved use before transfer, and document privacy screening. Store manifests or download/setup instructions, not raw images in this repository.

Checkpoint: capstone README links a separate approximately 16 MB `best.pt` file. Student supplied the original `best.pt` for the assignment, and its archive integrity and static state-dict keys were inspected. The expected SHA-256 is in `config/release.json`; see `evidence/checkpoint-inspection-2026-12-31.md`. Runtime compatibility and accuracy remain unverified. Do not publish the checkpoint or raw dataset files.


### Implemented capstone adaptations

- `src/ml/model.py`: inference-only EfficientNet-B0 architecture and input normalisation adapted from `src/models/cnn.py` and `src/app/demo.py` at the pinned snapshot. Strict checkpoint load with recorded expected hash; no downloaded pretrained weights.
- `src/ml/preprocessing.py`: same LANCZOS resize, mean-colour padding and raw orientation from `src/data/cache.py` and `src/features/classical.py`; new byte/pixel limits, format checks and metadata stripping.
- `src/ml/contract.py` and `src/ml/gate.py`: fixed seven-code order, score threshold and AP/precision/recall logic derived from `src/models/classical.py`, `src/data/splits.py` and `src/models/metrics.py`; new release thresholds and minimum class support. `src/ml/evaluate.py` is new deployment assessment code. Local synthetic tests are not performance evidence.
