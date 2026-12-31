# Workload bootstrap

Use the same AWS account/project and Mumbai region as the existing
`assistive-photo-identity` stack. Confirm the credits/billing coverage in this
account before launching any compute.

Download `workload.json` from this branch, upload it into AWS CloudShell and run:

```bash
aws cloudformation validate-template --template-body file://workload.json --region ap-south-1
aws cloudformation deploy --template-file workload.json --stack-name assistive-photo-workload --capabilities CAPABILITY_NAMED_IAM --region ap-south-1
aws cloudformation describe-stacks --stack-name assistive-photo-workload --region ap-south-1 --query 'Stacks[0].Outputs' --output table
```

The stack creates an encrypted, versioned, private artifact bucket; an immutable
ECR repository; a model package group; separate SageMaker processing and
serving execution roles; and project-scoped policies on the existing CI and CD
OIDC roles. It does not launch any billed compute. Storage and registry
resources are retained on stack deletion to prevent accidental loss; empty and
delete them deliberately after evidence capture. SageMaker controls service-generated
processing job names (the pipeline role is restricted to the processing-job
prefixes); the roles do not have administrative privileges. CI does not approve
models and CD does not register models.

The workload stack was deployed and scoped corrections were applied during the release and deployment runs; see [workload evidence](../evidence/workload-stack-2026-12-31.md) and [version 2 evidence](../evidence/deployment-demo-2026-12-31.md). Do not attach broader policies to work around
an error; diagnose the reported action/resource first.

No raw university-drive material, secrets or unscreened data should be uploaded.
Keep any prior privacy-screening record as private evidence; do not claim a
new review when reusing an existing one. Do not create an endpoint until the
pipeline registers a passing package and the package has been explicitly approved.
