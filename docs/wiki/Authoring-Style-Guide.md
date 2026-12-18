# Authoring Style Guide

Write for a reader who is trying the idea for the first time. State what they will observe, give them a short example, and ask them to explain the result. Keep chapter IDs and exercise keys stable for bookmarks and saved progress.

Use the helpers in [chapters/lib.py](../../chapters/lib.py) to write chapter blocks. Give headings stable anchors, use the existing callout conventions, and add outputs that readers can compare with their own. Keep runnable in-browser Python examples within the standard library. Put examples that need additional packages in clearly labeled local instructions.

Keep ASCII boxes aligned on a monospace grid and run `python3 tools/lint_ascii.py --quiet`. For shared widgets, put logic in `packages/widgets`, register browser views in `packages/labs`, then rebuild with `npm run labs`. Use the existing placement scripts and give each widget keyboard controls and readable feedback.

Follow [Architecture, Build, and Testing](Architecture-Build-and-Testing.md) to rebuild the book and check affected chapters.
