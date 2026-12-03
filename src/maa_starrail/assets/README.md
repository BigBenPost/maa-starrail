# Resource provenance

Pipeline, templates and pinned model manifests ship with this package; they do not search parent repositories or local MaaEnd installs. Game images/characters/art belong to their original rightsholders. Recognition/regression crops do not grant a new open-source license to game assets.

[provenance.json](provenance.json) records user-provided source-image SHA-256 values, crops, search regions, thresholds and required transformations. Raw account images are not packaged. Coordinates use the raw 1920×1080 client area with no scaling fallback.

[models.json](models.json) pins PP-OCRv4 Chinese-model URLs, sizes and SHA-256 values from MaaCommonAssets `dabcd4681ac990dc4361de26416d986abd80e4aa`. Weights are not committed; the explicit models command downloads/verifies them. See [upstream model information](https://github.com/MaaXYZ/MaaCommonAssets/blob/dabcd4681ac990dc4361de26416d986abd80e4aa/OCR/ppocr_v4/zh_cn/README.md).
