# Checkpoint archive inspection — 2026-12-31

The capstone `best.pt` archive was inspected directly without deserializing the pickle or executing the model.

- Size: 16,364,523 bytes.
- SHA-256: `be715bd931505647e1889fa1aea56cfc38206184040246773cbd83a623b0528e`.
- PyTorch ZIP archive: yes; CRC check passed for all entries (368).
- State dictionary metadata contains expected backbone parameter names and `flaw_head.weight`, `flaw_head.bias`, `unrec_head.weight`, `unrec_head.bias`.
- Static pickle opcode inspection found the expected OrderedDict and Torch storage/tensor reconstruction references. This is a structural check, **not** a proof of safety, correct tensor shapes, or model accuracy.

The file has not been committed. The expected hash is pinned in `config/release.json`. PyTorch and torchvision were unavailable during this initial inspection; runtime verification followed in the [cloud release](deployment-demo-2026-12-31.md).

At the time of inspection, the existing VizWiz source remained in university Drive. Subsequent release-set preparation is described in [dataset preparation](data-preparation-2026-12-31.md).
