# CLI demonstration

The following procedure reproduces the synthetic-image demonstration when the approved endpoint and published guardrail are available. The [final demonstration index](final-demonstration.md) maps the recorded video to the execution evidence.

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

See [resource teardown](../infra/RELEASE.md) for endpoint deletion and related cleanup.
