# Implementation and architecture plan

Original design record. For the implemented system and verified execution, see [architecture](architecture.md) and [deployment evidence](../evidence/deployment-demo-2026-12-31.md).

## Scope and constraints

- Reuse the seed-42 fine-tuned EfficientNet-B0 model from the capstone, rather than repeating model-comparison experiments.
- Preserve exact capstone inference preprocessing: raw stored orientation (no EXIF auto-rotation), 224 × 224 letterbox with ImageNet-mean padding, ImageNet normalization, seven sigmoid scores in the established output order. Strip metadata without changing the raw pixel orientation.
- Keep the capstone repository unchanged. Use a separate private assessment repository.
- The original design considered a local client; the completed prototype uses an authenticated CLI. No permanent public UI, database or event bus is required.
- Prototype only, not a production certification or substitute for a user's judgement. Use fabricated PII for tests, never real sensitive images or identifiers.

## Architecture

### Model release

```mermaid
flowchart TD
    A["Pinned checkpoint and screened dataset in S3"] --> B["SageMaker Pipeline: prepare candidate"]
    B --> C["Evaluate candidate on fixed release dataset"]
    C --> D{"All release criteria met?"}
    D -- No --> E["Fail execution; do not register"]
    D -- Yes --> F["Model Registry: PendingManualApproval"]
    F --> G["Manual review and approval"]
    G --> H["Separate GitHub Actions workflow via OIDC"]
    H --> I["Deploy exact approved artifact"]
    I --> J["SageMaker endpoint: IAM-authenticated smoke test and version verification"]
```

### Application inference

```mermaid
flowchart TD
    A["Authorised CLI client"] --> B["Validate image; remove metadata; preserve orientation"]
    B --> C["IAM-authenticated SageMaker inference"]
    C --> D["Validate scores and model version"]
    D --> E["Allowlist quality scores, retake status and action IDs"]
    E --> F["Bedrock Converse with guardrails"]
    F --> G{"Valid, safe and consistent result?"}
    G -- Yes --> H["Render accessible retake guidance from validated action codes"]
    G -- No --> I["Return deterministic capstone guidance"]
    F -- Timeout or dependency failure --> I
    C -- Unavailable or invalid response --> J["Return explicit unavailable status; no invented classification"]
```

## Model candidate and gate

The design reuses the existing checkpoint and uses a cloud-based preparation and evaluation pipeline with conditional registration. Candidate preparation is not model training.

The design calls for a fixed, versioned release-regression dataset with documented selection, labels and per-class support. Reused capstone validation data is not an independent holdout and is not used to tune the release thresholds. Data transfer is limited to approved, non-identifying material. Release metadata records code and model identity, dataset manifest, metrics and version; invalid class support or metrics prevent registration.

Proposed gates (all must pass), informed by the capstone validation report:

| Metric | Prototype floor | Prior capstone validation |
|---|---:|---:|
| Macro AP across six flaws | 0.60 | 0.692 |
| UNREC recall at 0.5 score threshold | 0.75 | 0.830 |
| UNREC precision at 0.5 score threshold | 0.45 | 0.523 |

These are provisional regression criteria, not evidence of readiness or guaranteed performance on a screened subset. Fix and justify the gates before the release run. Recalculate metrics for each candidate in the pipeline. Report per-label AP, precision, recall, F1 and positive counts. Locally evaluate a valid but underperforming candidate (e.g. randomised heads under a fixed seed), using the same gate function to demonstrate rejection. The negative control uses measured predictions and is ineligible for registration.

## Model deployment

Adapt the workshop's S3/ECR/CloudFormation and registry patterns; use pinned container digests, immutable candidate artifact hashes and scoped IAM roles. Keep model build and deployment separate. The deployment workflow accepts an exact versioned model package ARN, checks status and manual approval, deploys that registered artifact and verifies endpoint status, response schema and release identifier by authenticated invocation. Use GitHub OIDC, not long-lived AWS access keys committed or stored in the repository.

Document rollback to the previous approved package, verify its exact version, endpoint health and inference output, and explain trigger/alert criteria. Rollback is a documented recovery procedure.

## Foundation model and safeguards

- The application derives a strictly allowlisted payload from validated ML output (quality scores, retake status and permitted action IDs). Never send raw images, EXIF, filenames, contact details or arbitrary user text to Bedrock. Demonstrate with synthetic identifiers and a captured sanitised payload.
- Bedrock provides prioritisation of corrective actions for multiple detected flaws and structured guidance. Use a restrictive JSON schema, allowed action identifiers and consistency checks against the ML output; render guidance only through approved templates. Do not trust generated prose merely because it parses.
- Configure a published Bedrock guardrail and check intervention statuses; fail closed if guardrail configuration or validation fails. Test guarded unsafe content with fabricated inputs or controlled mock provider output and distinguish mocks from live calls.
- Preserve the original deterministic phrase-based advice for Bedrock failures, timeouts, invalid output and policy interventions. If ML inference fails, return a clear unavailable result instead of hallucinated advice.
- Operational evidence records status, release version and guardrail outcomes. Logs must not include original images, PII, secrets or full prompts/responses.

## Release lifecycle

Checkpoint and dataset verification → local evaluation and gate tests → AWS infrastructure provisioning → cloud evaluation and registration → manual approval → separate deployment workflow → authenticated inference and Bedrock safety tests → evidence collection and resource teardown.

## Cost controls

CPU inference is supported by the existing demo; benchmark before provisioning. Prefer short CPU evaluation jobs and short-lived hosting, avoid unnecessary GPU training and live blue/green overlap. Validate actual rates/credits, set cost alerts, and explicitly verify cleanup of endpoint, stacks, storage, containers and related resources. The target is zero out-of-pocket spending, not a guarantee.
