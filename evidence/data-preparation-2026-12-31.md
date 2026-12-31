# Evaluation release-set preparation (student-reported)

2026-12-31, university Drive / Colab. The student reported prior capstone
privacy screening and ran the bulk reuse/export process rather than a new
manual screen. The earlier review was not independently audited here.
Do not claim a fresh 213-image review. AWS transfer requires permission
and no real identifying information, as stated in the assignment.

Reported export: 213 prepared, 213 approved under prior screening, 0 rejected;
capstone validation half of val.json, partition seed 42, selection seed 20261231.
Selection was based on annotations, not model scores. Original names and EXIF
omitted, 224px longest edge, lossless PNG; manifest contains binary labels and
SHA-256 per image. This is a label-supplemented regression set, not independent
holdout or representative population sample.

Manifest SHA-256: `936b63456edefd48d3827ab7ac8a67e589944bf9c0f428d7bc1593f74718c8fe`.

| Label | Pos | Neg |
|---|---:|---:|
| BLR |91|122|
| BRT |22|191|
| DRK |20|193|
| FRM |115|98|
| OBS |20|193|
| ROT |43|170|
| UNREC |37|176|

All labels exceed the predeclared minimum class counts. This is evidence
of dataset preparation, not model performance or proof of approval provenance.
Source filenames, reviews, raw images and PII must not be in repository.
