# Authenticated application demonstration

After the model deployment workflow verifies an InService endpoint, run
the CLI from the repository root using the existing authenticated AWS
CloudShell session in Mumbai. No public UI, service keys or new always-on
service is required. Only use fabricated or approved images.

Download the repository ZIP and upload it to CloudShell; unpack and cd into
the repository root. Confirm the AWS caller is your project account. Install
the client libraries only if imports fail:
```bash
python3 -c 'import boto3; import PIL' || python3 -m pip install --user boto3 Pillow
```

Create the managed guardrail and published version:
```bash
aws cloudformation deploy --template-file infra/bedrock-safety.json --stack-name assistive-photo-safety --region ap-south-1
GUARDRAIL=$(aws cloudformation describe-stacks --stack-name assistive-photo-safety --region ap-south-1 --query "Stacks[0].Outputs[?OutputKey=='GuardrailId'].OutputValue|[0]" --output text)
GUARDRAIL_VERSION=$(aws cloudformation describe-stacks --stack-name assistive-photo-safety --region ap-south-1 --query "Stacks[0].Outputs[?OutputKey=='GuardrailVersion'].OutputValue|[0]" --output text)
echo "$GUARDRAIL $GUARDRAIL_VERSION"
python3 tests/fixtures/generate_image.py synthetic.png
python3 -m src.app.demo --image synthetic.png --guardrail-id "$GUARDRAIL" --guardrail-version "$GUARDRAIL_VERSION" --scenario live
```

A successful live scenario must show `status: ok`, `source: bedrock`,
`reason: validated`, the checkpoint hash, allowed numerical payload,
chosen action and a fixed application guidance phrase. A fallback is not
successful live FM evidence. The application supplies fabricated private
context which is intentionally not forwarded; see the mock request
inspection tests for proof of the private-context boundary.

The independent safety and availability cases:
```bash
python3 -m src.app.demo --image synthetic.png --guardrail-id "$GUARDRAIL" --guardrail-version "$GUARDRAIL_VERSION" --scenario guardrail-probe
python3 -m src.app.demo --image synthetic.png --guardrail-id "$GUARDRAIL" --guardrail-version "$GUARDRAIL_VERSION" --scenario invalid-output
python3 -m src.app.demo --image synthetic.png --guardrail-id "$GUARDRAIL" --guardrail-version "$GUARDRAIL_VERSION" --scenario provider-failure
```

The first invokes the actual managed Guardrail independently with fabricated
test PII, never the FM, and expects GUARDRAIL_INTERVENED. The latter two use
real authenticated custom-model inference but explicitly simulated Bedrock
invalid output and timeout, respectively. They should show safe deterministic
fallback. No unsafe provider text is shown. A failed endpoint or invalid
ML response stops the FM invocation and gives an unavailable status instead
of invented advice.

`python -m unittest discover -s tests -v` tests allowed schema, duplicate fields,
inconsistent actions, malformed responses, blocked output, truncation,
privacy boundary, wrong checkpoint, missing guardrail configuration and
dependency failures with mocks. They are not live API evidence.

After evidence capture and endpoint deletion, delete the guardrail stack:
```bash
aws cloudformation delete-stack --stack-name assistive-photo-safety --region ap-south-1
```
