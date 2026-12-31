# Run the model release

Existing trained EfficientNet-B0 checkpoint; no retraining step. The workshop's
MIT-licensed native SageMaker pipeline definition pattern is adapted for the
image quality release; evaluation and inference code reuses the student capstone.

Prerequisites: deployed workload stack, verified OIDC smoke workflow, credits in
the project account, and authorized evaluation dataset (no raw PII, only
verified screened and anonymised export). Do not upload the review CSV,
original image filenames, plan or original photos.

In AWS CloudShell (upload best.pt and release_eval.zip first):

```bash
REGION=ap-south-1
BUCKET="assistive-photo-$(aws sts get-caller-identity --query Account --output text)-$REGION"
CHECKPOINT=be715bd931505647e1889fa1aea56cfc38206184040246773cbd83a623b0528e
echo "$CHECKPOINT  best.pt" | sha256sum -c -
mkdir -p release_eval
unzip -n release_eval.zip -d release_eval
MANIFEST=$(sha256sum release_eval/manifest.csv | cut -d' ' -f1)
aws s3 cp best.pt "s3://$BUCKET/inputs/checkpoint/$CHECKPOINT/best.pt" --region "$REGION"
aws s3 sync release_eval/ "s3://$BUCKET/inputs/eval/$MANIFEST/" --region "$REGION" --exclude '*' --include 'manifest.csv' --include 'selection.json' --include 'images/*.png'
echo "Manifest SHA-256: $MANIFEST"
```

Do not launch if the SHA check fails. Workflow validates manifest, selection
count, each evaluation image hash and checkpoint bytes. Keep source image
approvals privately; the export is not representative/independent validation.

In Actions, run **Evaluate and register ML candidate** on main with the exact
manifest SHA-256. One processing instance only, 20 minute job cap, network
isolation. A failed threshold leads to a Fail step; passing creates a version
in `assistive-photo-quality` with PendingManualApproval. Check the execution
steps and actual evaluation.json before approving. Do not alter thresholds after
observing results merely to pass. Capture result JSON and registry version, not
private photos. A failed processing job is not the required local negative
control: separately run the actual randomised-head model locally (Colab) as
documented in src/ml/README.md.

Manually review the release report and approve only the correct passing package:

```bash
aws sagemaker list-model-packages --model-package-group-name assistive-photo-quality --region ap-south-1 --query 'ModelPackageSummaryList[].[ModelPackageArn,ModelApprovalStatus,ModelPackageStatus]' --output table
# Set VERSION after verifying its evaluation report:
VERSION=2  # Verified deployable release in this assessment; adjust for future releases.
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
PACKAGE="arn:aws:sagemaker:ap-south-1:$ACCOUNT:model-package/assistive-photo-quality/$VERSION"
aws sagemaker update-model-package --model-package-arn "$PACKAGE" --model-approval-status Approved --region ap-south-1
```

Then run **Deploy explicitly approved model** on main with that version.
This separate workflow checks approval and completion, uses the immutable
registry package, verifies endpoint/config/model linkage and invokes the
endpoint using AWS IAM credentials on a synthetic image. It never approves a
candidate. Do not run it until prepared to capture evidence and clean up the
endpoint; it runs continuously once InService.

Rollback: identify the previous known-good approved package and its recorded
checkpoint/config and inference baseline, then dispatch the same CD workflow
with its explicit registry version. Verify the endpoint config, model's package
ARN, checkpoint SHA and synthetic inference output. If the previous version is
no longer approved, stop and escalate; do not bypass the approval gate. A live
rollback is not required by the assessment. Version 1 was approved but failed hosting compatibility; do not treat it as a known-good rollback target. Version 2 is the first verified deployable release.

After recording evidence (including the managed FM scenario), delete the
endpoint to stop ongoing inference instance charges:

```bash
aws sagemaker delete-endpoint --endpoint-name assistive-photo-quality --region ap-south-1
aws sagemaker wait endpoint-deleted --endpoint-name assistive-photo-quality --region ap-south-1
```

Delete unused endpoint configurations and model entities after verifying no
endpoint references them. Retain intended registry and artifact evidence only
as long as necessary. The stack retains S3/ECR/registry resources deliberately.
Actual release and inference evidence is linked in the root README. Cleanup and cost have not yet been confirmed.
