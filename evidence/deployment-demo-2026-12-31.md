# Verified deployment and application evidence — 2026-12-31

## Cloud release and deployment

- [Corrected ML release run](https://github.com/ShenalPerera/mdsai-applied-ai-deployment/actions/runs/52926195659): success; immutable image manifest type `application/vnd.docker.distribution.manifest.v2+json`; native execution `zxsp87yt22us`. EvaluateExistingModel and EvaluationGate succeeded (Outcome True), RegisterCandidate succeeded and created assistive-photo-quality/2. The [version 2 numeric report](cloud-evaluation-v2.json) was retrieved by the student from S3 at `releases/zxsp87yt22us/evaluation/evaluation.json`; the supplied JSON matches the separately captured version 1 report, including all per-label results, checkpoint and manifest hashes. Macro AP 0.7563683712935382, UNREC recall 0.8648648648648649, UNREC precision 0.47058823529411764; all three gates passed.
- Student CloudShell explicitly verified package version 2 as Approved.
- [Separate CD run](https://github.com/ShenalPerera/mdsai-applied-ai-deployment/actions/runs/52927334755), attempt 1: CreateModel and CreateEndpointConfig succeeded, CreateEndpoint denied on endpoint-config ARN. [Scoped fix](https://github.com/ShenalPerera/mdsai-applied-ai-deployment/pull/4) applied via CloudFormation. Attempt 2: success, including authenticated synthetic inference and response validation. Verified endpoint assistive-photo-quality -> configuration assistive-photo-v2-52927334755-2 -> model assistive-photo-v2-52927334755-2 -> registry package assistive-photo-quality/2. No live rollback has been attempted. Version 1 is not a known-good hosting version.

## Application demo

The following results were supplied from actual student CloudShell execution after deployment. The successful managed call and guardrail probe are live; the invalid response and provider timeout are deliberately injected test doubles, with real SageMaker inference in both scenarios.

- Fixture: generated synthetic.png, not an original dataset or personal image.
- Actual prediction on live test and both injected failure scenarios: BLR 0.018692772835493088, BRT 0.04302220046520233, DRK 0.22941361367702484, FRM 0.16277433931827545, OBS 0.014841253869235516, ROT 0.04840806499123573, UNREC 0.676103413105011; retake true.
- Returned checkpoint SHA-256: be715bd931505647e1889fa1aea56cfc38206184040246773cbd83a623b0528e.
- Guardrail published version: 1.
- Allowlisted Bedrock input: quality scores rounded to four decimal places, retake true, allowed_actions ["RETAKE"]. Fabricated private fields were provided locally but not forwarded. The source code and tests verify the allowlist; no claim of independent network traffic audit.
- Live managed call: status ok, source bedrock, reason validated, action RETAKE; Bedrock request ID 056b8881-e4ea-495c-9f35-4c5a0107a2f3.
- Invalid output simulation: status ok, source fallback, reason invalid_provider_output, action RETAKE.
- Provider failure simulation: status ok, source fallback, reason provider_unavailable, action RETAKE.
- Live guardrail probe, fabricated PII: action GUARDRAIL_INTERVENED, blocked true.
- All three guidance-producing scenarios returned the fixed text: "The image may be difficult to recognize. Try another photo if safe."
- Earlier misconfigured call with absent guardrail variables safely returned fallback with reason guardrail_not_configured; reloading the published guardrail outputs resolved it without code changes.

## Limitations and remaining steps

Evidence demonstrates a working prototype, not clinical or accessibility validation. The 213-image release set is label-supplemented capstone validation reuse and not independent. The simulated provider failures are not evidence of an actual provider outage. The final video has been recorded and checked (see [video evidence index](../docs/final-demonstration.md)). Final submission, lecturer access and endpoint cleanup remain unconfirmed.
