# Tests

Run from the repository root with Pillow, NumPy and scikit-learn installed:

```bash
python -m unittest discover -s tests -v
python -m compileall -q src tests infra scripts
```

The 20 local tests cover preprocessing, release-gate decisions, dataset helper and pixel parity, native pipeline structure, privacy allowlisting, output validation, guardrail and dependency failure handling using synthetic fixtures and mock clients. All 20 passed on the final source audit. See [local test evidence](../evidence/local-tests-2026-12-31.md). These tests are distinct from the actual local negative-control evaluation and live AWS verification. Generate the non-identifying fixture using `python tests/fixtures/generate_image.py synthetic.png`.
