# Implementation and architecture plan

Status: design, not evidence of implementation.

## Scope and constraints

- Reuse the seed-42 fine-tuned EfficientNet-B0 model from the capstone, rather than repeating model-comparison experiments.
- Preserve exact capstone inference preprocessing: raw stored orientation (no EXIF auto-rotation), 224 × 224 letterbox with ImageNet-mean padding, ImageNet normalization, seven sigmoid scores in the established output order. Strip metadata without changing the raw pixel orientation.
- Keep the capstone repository unchanged. Use a separate private assessment repository.
- The application may be a local Gradio client invoking actual cloud services; no permanent public UI, database or event bus is required.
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
    A["Gradio / authorised client"] --> B["Validate image; remove metadata; preserve orientation"]
    B --> C["IAM-authenticated SageMaker inference"]
    C --> D["Validate scores and model version"]
    D --> E["Allowlist quality scores and permitted preferences only"]
    E --> F["Bedrock Converse with guardrails"]
    F --> G{"Valid, safe and consistent result?"}
    G -- Yes --> H["Render accessible retake guidance from validated action codes"]
    G -- No --> I["Return deterministic capstone guidance"]
    F -- Timeout or dependency failure --> I
    C -- Unavailable or invalid response --> J["Return explicit unavailable status; no invented classification"]
```

## Model candidate and gate

The brief allows reuse of an existing model. The initial design uses a cloud-based candidate preparation and evaluation pipeline, with automated conditional registration; the preparation step is not described as training. Confirm that this satisfies the lecturer's expectation of an automated ML pipeline. If a training job is required, add bounded, genuine fine-tuning from the existing checkpoint using a disjoint approved training set.

Use a fixed, versioned, privacy-screened release-regression dataset with documented selection, labels and per-class positive counts. Do not claim that the capstone's already-reported test set is a new independent holdout; do not tune thresholds on it. Validate dataset approval/licence, minimise transferred data, and exclude images containing real PII. Record code commit, model hash, dataset manifest hash, metrics, runtime and release version. Stop if class support or metrics are invalid.

Proposed gates (all must pass), informed by the capstone validation report:

| Metric | Prototype floor | Prior capstone validation |
|---|---:|---:|
| Macro AP across six flaws | 0.60 | 0.692 |
| UNREC recall at 0.5 score threshold | 0.75 | 0.830 |
| UNREC precision at 0.5 score threshold | 0.45 | 0.523 |

These are provisional regression criteria, not evidence of readiness or guaranteed performance on a screened subset. Fix and justify the gates before the release run. Recalculate metrics for each candidate in the pipeline. Report per-label AP, precision, recall, F1 and positive counts. Locally evaluate a valid but underperforming candidate (e.g. randomised heads under a fixed seed), using the same gate function to demonstrate rejection. Do not fabricate scores or register it.

## Model deployment

Adapt the workshop's S3/ECR/CloudFormation and registry patterns; use pinned container digests, immutable candidate artifact hashes and scoped IAM roles. Keep model build and deployment separate. The deployment workflow accepts an exact versioned model package ARN, checks status and manual approval, deploys that registered artifact and verifies endpoint status, response schema and release identifier by authenticated invocation. Use GitHub OIDC, not long-lived AWS access keys committed or stored in the repository.

Document rollback to the previous approved package, verify its exact version, endpoint health and inference output, and explain trigger/alert criteria. The assessment does not require a live rollback.

## Foundation model and safeguards

- The application derives a strictly allowlisted payload from validated ML output (quality codes, scores and permitted preferences). Never send raw images, EXIF, filenames, contact details or arbitrary user text to Bedrock. Demonstrate with synthetic identifiers and a captured sanitised payload.
- Bedrock provides prioritisation of corrective actions for multiple detected flaws and structured guidance. Use a restrictive JSON schema, allowed action identifiers and consistency checks against the ML output; render guidance only through approved templates. Do not trust generated prose merely because it parses.
- Configure a published Bedrock guardrail and check intervention statuses; fail closed if guardrail configuration or validation fails. Test guarded unsafe content with fabricated inputs or controlled mock provider output and distinguish mocks from live calls.
- Preserve the original deterministic phrase-based advice for Bedrock failures, timeouts, invalid output and policy interventions. If ML inference fails, return a clear unavailable result instead of hallucinated advice.
- Logs record status, version, request correlation, timing and guardrail outcome; never log original images, PII, secrets or full prompts/responses.

## Execution order

1. Submit proposal; clarify whether cloud training is explicitly needed.
2. Obtain and verify the existing checkpoint, confirm data approval and permissions.
3. Test local image inference and packaging; add release evaluation/gate tests.
4. Verify AWS account, credit balance, region, service availability and quotas; agree cost limit before provisioning.
5. Adapt workshop infrastructure and execute an automated cloud model pipeline.
6. Approve candidate and deploy exact approved package with separate GitHub Actions workflow; capture authenticated smoke test.
7. Integrate live Bedrock and validate privacy, guards and safe failure handling.
8. Capture sanitised evidence, finish one-page technical decision note, record video no longer than five minutes, and delete provisioned resources after validation.

## Cost controls

CPU inference is supported by the existing demo; benchmark before provisioning. Prefer short CPU evaluation jobs and short-lived hosting, avoid unnecessary GPU training and live blue/green overlap. Validate actual rates/credits, set cost alerts, and explicitly verify cleanup of endpoint, stacks, storage, containers and related resources. The target is zero out-of-pocket spending, not a guarantee.
