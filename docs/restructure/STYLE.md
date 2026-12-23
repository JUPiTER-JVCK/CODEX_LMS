# Phase 4 editorial guide

Pilot draft for Gate 4. Only files, code-hello and code-vars are in scope until Gotti reviews the three chapters and their changes.

## Shape

Keep the title, subtitle, time, level and observable goals. Follow the goals with up to three links to earlier chapters the reader needs. Open with a situation that follows from the previous chapter. Let readers see why the next step matters, watch it work and try it. Link each section to the last.

Put Common mistakes and a three-to-six sentence In short before Practice. Keep exercises, checkpoint and project together. Move runs of three or more cards into Command reference. A command card may stay inline when the paragraph immediately before it teaches that command. Follow with the practice terminal if available, See it for real, then Key terms and what comes next. Project, Field Project and Reference chapters retain their internal shape. Write needs and summary last, checking the audit against the final text.

## Voice and terminology

Address an adult reader directly. Explain a new technical term in its first sentence. Give each paragraph one point. Supply missing steps, retain dry humour where it helps and preserve the technical depth regardless of word count. Name the topic in each heading. Keep a friendly subtitle when useful. Pin the existing ID before changing heading text.

Use British spelling in prose. Preserve code, commands, product names, quotations, interface labels and locked boxes exactly. Prefer programme for a course, program for software, file name for the name alone, path for a location, folder in Finder and directory at the shell. Terminal is the app, the shell interprets commands and the prompt marks where input begins. Use sign in as a verb, output for what a program prints and return value for what it gives back to its caller. Retain precise chapter-specific distinctions.

## Verification

Separate structural and prose commits. Keep IDs and all warning text. Log misplaced material in later.md. Verify changed examples with test/blocks.py CHAPTER --update. Compare claims against the recorded cutoff with tools/restructure.py facts phase3 BRANCH CHAPTER. Account for every flagged difference and re-read sections shortened over ten percent. A second reader compares both versions without the author's notes. Answer each point and record changed claims in changes/. Incorporate Gotti’s Gate 4 corrections here before expanding beyond the pilot.
