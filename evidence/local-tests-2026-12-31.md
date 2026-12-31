# Local tests — 2026-12-31

Ran `python -m unittest discover -s tests -v` against the source in the
assessment workspace (not a live cloud system).

Result: 20 tests passed.

- Release evaluation gate: five synthetic tests.
- Preprocessing: three synthetic tests.
- Dataset preparation and preprocessing parity: one synthetic test.
- Native pipeline conditional structure: two tests.
- Foundation-model safety: nine mock-client tests including private context
  exclusion, invalid/unsafe output, guardrail intervention, truncated output,
  missing guardrail version, provider timeout, wrong checkpoint, endpoint
  dependency failure and schema validation.

No checkpoint runtime inference, AWS model evaluation, live guardrail
deployment, managed application call or endpoint test is claimed by these
local tests. Record those actual results separately.
