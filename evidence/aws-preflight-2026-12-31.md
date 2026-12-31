# AWS preflight — 2026-12-31

Source: student-provided AWS console screenshots and CloudShell command results. This is a redacted summary of observed results, not evidence of provisioned or deployed resources.

Region: `ap-south-1` (Mumbai). The project console and both SageMaker AI and Bedrock console pages loaded. The student showed a free-plan balance of USD 100; confirm that the selected project is covered by that balance before provisioning.

| Read-only check | Observed result |
|---|---|
| `aws sagemaker list-pipelines --region ap-south-1` | Successful; `PipelineSummaries: []` |
| `aws iam list-open-id-connect-providers` | Successful; `OpenIDConnectProviderList: []` |
| SageMaker Service Quotas, `ml.m5.large` endpoint usage | 16 |
| SageMaker Service Quotas, `ml.m5.large` and `ml.m5.xlarge` training/processing job usage | 0 for the listed training/processing quotas |
| SageMaker Service Quotas, `ml.t3.medium` processing job usage | 4 |
| SageMaker Service Quotas, `ml.t3.large` processing job usage | 4 |
| SageMaker Service Quotas, `ml.t3.xlarge` processing job usage | 2 |
| SageMaker Service Quotas, `ml.g5.xlarge` training job usage | 1 |
| `aws bedrock list-foundation-models --region ap-south-1 --by-provider Amazon` | Nova Micro (`amazon.nova-micro-v1:0`) listed as ACTIVE; text input/output, `INFERENCE_PROFILE` |
| `aws bedrock list-inference-profiles --region ap-south-1 --type-equals SYSTEM_DEFINED` | `apac.amazon.nova-micro-v1:0` ACTIVE |

The Service Quotas command temporarily returned `TooManyRequestsException` but a later retry completed. The initial filtered Bedrock listing returned `[null, null]`; the unfiltered listing succeeded.

## Proposed configuration (subject to runtime verification)

- SageMaker processing: one `ml.t3.large` for preparation/evaluation, bounded job duration. Re-evaluate supported instance types and actual costs when implementing.
- SageMaker inference: one `ml.m5.large`; provision only for the demonstration/test window and delete afterward.
- Bedrock: `apac.amazon.nova-micro-v1:0` through Converse. The profile may route inference within APAC, so send only validated numerical quality scores and allowlisted preferences, never raw images or identifiers.
- GitHub Actions: repository-specific OIDC trust and short-lived role credentials; no static keys.

A quota or active profile is not proof of permission or of successful resource allocation. No AWS create/update call was evidenced in this session. A subsequent Bedrock invocation succeeded as documented below. Remaining checks: same-project billing coverage, Guardrails availability, scoped IAM creation, actual processing job, endpoint deployment, and cleanup. No account identifiers or credentials are recorded here.

## Bedrock runtime smoke test (same date)

Student ran `aws bedrock-runtime converse` against `apac.amazon.nova-micro-v1:0`, with a synthetic prompt requesting one short tip for a blurry image, `maxTokens=40` and `temperature=0.2`. The request returned HTTP/API success and relevant text about camera stability. Reported input/output/total tokens: 10/40/50; service latency 536 ms. Stop reason: `max_tokens`, and the reply was truncated. This verifies an invocation path from the student's CloudShell identity, **not** a complete application integration, validated structured response, guardrail, safe fallback, or deployment-role authorization. Subsequent integration must validate response completeness and safety before displaying approved guidance.
