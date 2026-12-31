# Source provenance and reuse

| Source | Snapshot | Reuse |
|---|---|---|
| [Assistive photography capstone](https://github.com/ShenalPerera/mdsai-capstone-2026) | e407c2c14b384bc1f8fc1cd091a32387883f3633 | EfficientNet-B0 checkpoint, inference architecture, pixel preprocessing, labels, quality metrics and feedback concepts |
| [SageMaker workshop](https://github.com/rav94/sagemaker-ai-signal-to-action-workshop) | Uploaded ZIP identified by 5454c52523bef9d89b21fedf38b1a65a1022b791 | Native DAG JSON structure and conditional registration adapted in infra/pipeline_definition.py; AWS registry and separation of workflows |
| [Bedrock workshop](https://github.com/rav94/ai-signal-insight-action-workshop) | Uploaded ZIP identified by 74b0a0ea2fac41946e98e33c103652656b427cb9 | Managed Converse, guardrail and safety/fallback concepts; new app adapter and tests |

Both workshops are MIT-licensed. License notices are retained in
[licenses/sagemaker-workshop-MIT.txt](../licenses/sagemaker-workshop-MIT.txt) and
[licenses/bedrock-workshop-MIT.txt](../licenses/bedrock-workshop-MIT.txt).

Capstone adaptations: src/ml/model.py (from src/models/cnn.py and src/app/demo.py),
src/ml/preprocessing.py (src/data/cache.py and src/features/classical.py),
src/ml/contract.py and src/ml/gate.py (quality codes and AP, recall, precision).
Deployment-specific implementation: hash-pinned checkpoint and manifest verification,
release data selection/export, scoped OIDC/CloudFormation, CPU cloud
evaluation and packaging, evaluation thresholds, separate registry/CD,
authenticated endpoint, strict application boundary, versioned Bedrock
Guardrail, restricted action schema, deterministic fallback, tests and docs.
Attribution and disclosure remain subject to the course requirements.

VizWiz-QualityIssues: Chiu, T.-Y., Zhao, Y., Gurari, D., “Assessing Image
Quality Issues for Real-World Problems”, CVPR 2020. The capstone README
identifies CC BY 4.0. Use and transfer are subject to applicable dataset and university permissions. The prepared release set reuses the capstone validation partition and is not independent. Prior screening was reported; see [dataset preparation](../evidence/data-preparation-2026-12-31.md) for limitations.

The original capstone best.pt archive integrity and static state-dict keys were inspected; see [checkpoint inspection](../evidence/checkpoint-inspection-2026-12-31.md). The
expected checkpoint SHA-256 is pinned in config/release.json. No binary
model artifact or personal dataset files are committed.
