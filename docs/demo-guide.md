# Demonstration guide (maximum five minutes)

This is the original recording guide. For the actual final video timestamps and supporting evidence, use the [final demonstration index](final-demonstration.md).

Record the actual screens; use the synthetic fixture only. Hide credentials, raw dataset photos and private identifying information. Do not claim an independently held-out test set or a live rollback.

| Time | Show and explain |
|---|---|
| 0:00–0:30 | Use case, reuse of trained EfficientNet-B0; architecture diagram; deployment focus. |
| 0:30–1:20 | GitHub release run 52926195659, SageMaker pipeline and true evaluation gate; evaluation report and local random-head negative control (v2 macro AP 0.756 vs 0.239, recall 0.865 vs 0.405, precision 0.471 vs 0.188); regression set, not independent. Version 2 actual S3 report is recorded in evidence/cloud-evaluation-v2.json. |
| 1:20–2:05 | Registry model version 2 Approved, separate CD run 52927334755 attempt 2; trace endpoint to package and validated signed inference. Explain rollback to a previously verified, still-approved version; v1 is not compatible with hosting. |
| 2:05–3:20 | CloudShell run live demo; show real Bedrock request ID, validated RETAKE, allowlisted scores and app-owned guidance; original image goes only to SageMaker. |
| 3:20–4:30 | Run invalid-output, provider-failure and guardrail-probe; explicitly distinguish injected failures from the live managed guardrail. Show fallback reasons and GUARDRAIL_INTERVENED. |
| 4:30–4:55 | Repository evidence matrix, limitations, and resource cleanup plan. |

## Demonstration commands

From the repository root in an authenticated CloudShell, load the guardrail outputs as documented in src/app/README.md and generate synthetic.png using tests/fixtures/generate_image.py. Then:

```bash
for SCENARIO in live invalid-output provider-failure guardrail-probe; do
  echo "===== $SCENARIO ====="
  python3 -m src.app.demo --image synthetic.png \
    --guardrail-id "$GUARDRAIL" --guardrail-version "$GUARDRAIL_VERSION" \
    --scenario "$SCENARIO"
done
```

After recording and capturing evidence, delete the endpoint per infra/RELEASE.md to prevent ongoing compute charges. Confirm video length and submission requirements in Moodle; do not assume the proposal was submitted.
