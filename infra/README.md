# Cloud infrastructure

## Stage 1: GitHub identity bootstrap

Status: the identity-only CloudFormation stack was successfully deployed in Mumbai; both manually triggered GitHub Actions STS jobs succeeded (see [evidence](../evidence/oidc-smoke-2026-12-31.md)). This creates only an IAM OIDC provider and two named IAM roles. No workload policies are attached; the roles cannot run SageMaker or create resources until separately scoped permissions are added.

The OIDC trust requires the exact `main` branch in this repository and the STS audience. For this newly created GitHub repository, use the immutable subject (owner/repository numeric IDs) described in [GitHub's AWS OIDC documentation](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws). Both roles deliberately share the same branch-level trust for this prototype; separate workflow permissions will be scoped by AWS policies, and the deployment workflow will require the exact manually approved model package. This does not enforce separation of individual GitHub workflows at the identity-provider level.

1. Confirm the CloudShell is in the intended project/account and Mumbai region. The preflight showed no existing OIDC providers; if one has since been created, stop and inspect rather than attempting to replace it.
2. Download [github-oidc.json](github-oidc.json) from the reviewed branch and upload to CloudShell. Validate first:

```bash
aws cloudformation validate-template --template-body file://github-oidc.json --region ap-south-1
```

3. After reviewing the resources and trust policy, deploy:

```bash
aws cloudformation deploy --template-file github-oidc.json \
  --stack-name assistive-photo-identity --capabilities CAPABILITY_NAMED_IAM \
  --region ap-south-1 --no-fail-on-empty-changeset
aws cloudformation describe-stacks --stack-name assistive-photo-identity \
  --region ap-south-1 --query 'Stacks[0].Outputs' --output table
```

4. Set GitHub repository Actions variables `AWS_PIPELINE_ROLE_ARN` and `AWS_DEPLOY_ROLE_ARN` to the corresponding outputs (`PipelineRoleArn`, `DeploymentRoleArn`). These are identifiers, not AWS credentials. Do not create or share static access keys.
5. After reviewing and merging the workflow to `main`, manually run **AWS OIDC identity smoke test**. Both jobs must succeed. This verifies STS identity only. The workflow runs only on main and has no automatic deployment trigger.
6. If STS fails with a subject mismatch, verify the repository's token subject configuration without publishing the JWT; correct the exact trust condition rather than widening it. If CloudFormation fails, inspect stack events and do not add broad IAM policies or upgrade the account blindly.

Cleanup, after dependent roles/policies/workflows are no longer required:

```bash
aws cloudformation delete-stack --stack-name assistive-photo-identity --region ap-south-1
aws cloudformation wait stack-delete-complete --stack-name assistive-photo-identity --region ap-south-1
```

## Subsequent stages

The [workload stack](WORKLOAD.md), native evaluation pipeline and separate [approved-model deployment](RELEASE.md), and [Bedrock guardrail and application](../src/app/README.md) have been implemented. See [verified release and deployment evidence](../evidence/deployment-demo-2026-12-31.md). Confirm billing coverage and data approval before new compute is provisioned; cleanup remains to be confirmed.
