# Wave 1 capture branch

This folder exists only on `cursor/step4-captures-f98c`. Do not merge that branch into `expand/v4` or `main`.

The workflow runs on an Ubuntu 24.04 GitHub runner. Every capture command has a time limit. A later failure keeps the earlier results. The workflow uploads those results only after the token and key check has passed. It does not publish tokens, keys, the Trivy cache, or image tarballs.

The EDID dumps use the invented maker `ZXQ`. `NVL` is registered to Novell Inc and is not used.
