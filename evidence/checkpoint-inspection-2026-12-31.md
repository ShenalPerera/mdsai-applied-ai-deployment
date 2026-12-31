# Checkpoint archive inspection — 2026-12-31

Student uploaded their own capstone `best.pt` file for the deployment assignment. Examined the bytes directly without deserializing the pickle or executing the model.

- Size: 16,364,523 bytes.
- SHA-256: `be715bd931505647e1889fa1aea56cfc38206184040246773cbd83a623b0528e`.
- PyTorch ZIP archive: yes; CRC check passed for all entries (368).
- State dictionary metadata contains expected backbone parameter names and `flaw_head.weight`, `flaw_head.bias`, `unrec_head.weight`, `unrec_head.bias`.
- Static pickle opcode inspection found the expected OrderedDict and Torch storage/tensor reconstruction references. This is a structural check, **not** a proof of safety, correct tensor shapes, or model accuracy.

The file has not been committed. The expected hash is pinned in `config/release.json`. PyTorch and torchvision were unavailable in the local workspace; strict state-dict load and inference remain pending in a compatible patched runtime.

The student confirmed an existing VizWiz dataset copy in their university Google Drive. No data has been transferred to AWS or inspected yet. Prepare a screened subset within their authorized Colab session and verify university/dataset permissions before transfer; do not ask for public sharing or publish source photos.
