# Initial local unit verification

Command: `python -m unittest discover -s tests -v`

Observed: 8 tests passed in the development environment. `python -m compileall -q src tests` also succeeded.

- 3 synthetic image tests: resize/padding, raw EXIF orientation plus metadata removal, rejection of unsupported format.
- 5 synthetic score tests: passing gate, constant-score failure, missing key, nonfinite scores and absent positive/negative support.

These are **synthetic unit tests**, not actual checkpoint inference, actual bad-model evaluation, performance, cloud job, or registration tests. PyTorch and torchvision were unavailable in the local workspace. Real checkpoint compatibility, evaluation and cloud integration remain outstanding.
