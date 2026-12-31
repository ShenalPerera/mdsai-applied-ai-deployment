# GitHub → AWS OIDC authentication smoke test

Run: https://github.com/ShenalPerera/mdsai-applied-ai-deployment/actions/runs/52912922064

Trigger: manual workflow_dispatch on main, commit `67071c53dd7e6c4b6ec67969c75bfec82df87acc`. Observed conclusion: success.

| Job | Outcome | Redacted STS identity |
|---|---|---|
| identity (AWS_PIPELINE_ROLE_ARN) | success | assumed-role/assistive-photo-pipeline-oidc/github-oidc-smoke |
| identity (AWS_DEPLOY_ROLE_ARN) | success | assumed-role/assistive-photo-deploy-oidc/github-oidc-smoke |

Both jobs succeeded at variable validation, OIDC assumption, and caller-identity verification. The redacted identity strings were checked in actual GitHub job logs; full account identifiers and credentials are not included. This verifies short-lived identities, not ML pipeline execution, workload authorization, deployment, or model inference. The roles intentionally have no workload permissions at this stage.
