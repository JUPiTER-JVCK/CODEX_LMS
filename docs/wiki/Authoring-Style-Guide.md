# Authoring Style Guide

Write for a reader who is trying the idea for the first time. State what they will observe, give them a short example, and ask them to explain the result. Keep chapter IDs and exercise keys stable for bookmarks and saved progress.

Use the helpers in [chapters/lib.py](../../chapters/lib.py) to write chapter blocks. Give headings stable anchors, use the existing callout conventions, and add outputs that readers can compare with their own. Keep runnable in-browser Python examples within the standard library. Put examples that need additional packages in clearly labeled local instructions.

## Shape of a chapter

Teaching chapters follow this order. A part the chapter does not have is not added to fill the shape, except **In short**. Project and Field Project chapters keep their own shape, with the same head and end. Reference chapters keep their own shape: Cheat Sheets, Cisco IOS and Wireshark Cheat Sheet end at Practice, Posters ends at Key terms and what comes next, and Common Mac Errors and Fixes ends at Checkpoint.

1. Title, subtitle, study time and level.
2. **After this chapter you can** (the goals), then **Before this chapter** with at most three earlier chapters, where that line is present.
3. An opening situation: why anyone needs the idea.
4. Sections that explain, show and ask the reader to try. A lab, a short program or a file to open comes early. Show the mechanism in small code that runs, then the tool that professionals use for it.
5. **Common mistakes**, where the chapter has them, then **In short**: three to six sentences.
6. **Practice**: exercises, a checkpoint, and a project the reader can keep.
7. **Command reference** for cards that would interrupt the text, then **Try it in the practice terminal** where that exists, then **See it for real** where that exists.
8. **Key terms and what comes next**. The last paragraph links to the chapter that really comes next.

Headings name the topic. Keep a heading’s ID when you change its words. British spelling in prose.

Every exercise needs `hints` and `why`. A hint moves the reader one step and does not give the answer away. `why` says what the solution shows, not only that it works. Exercises in Python and JavaScript also need a `starter` that fails the check and a `check` whose messages help.

State versions and dates for anything that ages, such as a program, a price, a law, or a standard, and check them against the source on the day you write. Prefer a sentence that will still be true in two years.

## Helpers for the newer parts

[chapters/more.py](../../chapters/more.py) adds these to the helpers of `lib.py`. Import it with `from more import *`.

| Helper | Use |
| --- | --- |
| `LAB(id, about, title)` | An Apex lab. `about` tells the reader what to try and what to look for. Each lab has one place in the book. Run `npm run apex` after adding one. |
| `SQL(sql, title, about, db, setup, tasks)` | A query that the reader can change and run on real SQLite. `db` names a practice database: `network`, `events`, `office`, or `campus`. Run `tools/sqllab.py --results` after a change. |
| `SEQ(title, actors, steps, verdict)` | A conversation between programs, one message at a time. |
| `POSTER(id, note)` | A figure by Ange Albertini, with the credit that its license asks for. |
| `EXPECT(…)` | The short table that closes a long section: what the reader may see, and what it means. |
| `SHELF(place, about)` | A shelf of format sheets at a chapter section, from `chapters/anatomy.py`. |
| `INDEX(about)` | The searchable File Reference index, from `chapters/anatomy.py`. |

[chapters/buildkit.py](../../chapters/buildkit.py) is for the build projects. The files of a project live in `labs/projects/NAME/`, where `test/projects.py` runs them. The chapter shows them with `SRC`, offers them for saving with `KIT`, and plays web projects in the page with `PLAY`, so text and code cannot drift apart. [chapters/itp.py](../../chapters/itp.py) does the same for the Field Projects, whose files come from `tools/make_itp_samples.py`.

## Diagrams and widgets

Keep ASCII boxes aligned on a monospace grid and run `python3 tools/lint_ascii.py --quiet`. For shared widgets, put logic in `packages/widgets`, register browser views in `packages/labs`, then rebuild with `npm run labs`. Write a lab into its chapter, or into `data/placements.json` if it belongs at the end of a section. Give each widget keyboard controls and readable feedback, and look at it in both themes and at 390 px.

## Before you commit

```sh
python3 tools/chapters.py && python3 tools/build.py && python3 tools/sync_docs.py
python3 test/blocks.py CHAPTER_ID --update      # stores the output of new examples
python3 tools/chapters.py && python3 tools/build.py
python3 test/links.py
```

Follow [Architecture, Build, and Testing](Architecture-Build-and-Testing.md) to rebuild the packs and run the other checks.
