# How the text is edited

For every editor of Phase 4, and for the second reader. The plan's Tasks 4.2 and 4.4 are the source. Gotti's corrections at Gate 4 go in here before any other chapter is touched.

## The shape of a chapter

```
 Title, subtitle, time, level
 After this chapter you can ...        goals
 Before this chapter                   needs: up to three earlier chapters
 Opening situation                     why anyone needs this
 Sections                              explain, show, try
 Common mistakes
 In short                              summary: three to six sentences
 Practice                              exercises, checkpoint, project
 Command reference                     cards that would interrupt the text
 Try it in the practice terminal       where it exists
 See it for real
 Key terms and what comes next         the chapter's terms, then the link onward
```

Project, Field Project and Reference chapters keep their own shape, with the same head and end. A part that a chapter does not have yet is not invented to fill the shape, except "In short".

## Text

- **Headings name the topic.** The friendly half may stay after a colon: "Sagas: undo a long transaction step by step".
- **Write the old ID into `H2()` or the block before changing a heading.** Readers' progress and links use it.
- **A technical term is explained where it first appears**, in the same sentence.
- **One word for one thing.** See the list below.
- **A paragraph makes one point.** A compressed or clever sentence gets the missing step written out.
- **Tone:** an experienced teacher addressing an adult. Keep the dry humour where it carries the point.
- **Level of detail stays.** Do not simplify the technical content, and do not shorten a section to hit a length.
- **Each chapter opens from where the last one ended**, and each section from the one before it.
- **British spelling in prose.** Code, commands, product names, quotations, interface labels and locked warning boxes stay as they are.

## What not to touch

- **Nothing moves between chapters.** A section that still seems misplaced goes into `later.md`.
- **Locked warning boxes.** Only the target of a link, the title inside a link and the place of the box may change. Anything else goes into `locked-changes.md` and waits for Gotti.
- **A suspected factual error** goes into `errata.md`. From Phase 4 on, correct it only where a source or a test run proves it, in its own commit, and record it.
- **Numbers, commands and limiting words** ("only", "never", "unless") keep their meaning.

## Command cards

- Move a run of three or more cards into "Command reference".
- A card stays in the text only if the paragraph before it teaches that command.
- A section never loses its explanation. Where the moved cards were the only one, the section gets a sentence that says what each command does, with a link to its group in the reference. In `py-data`, where a card explains more than a sentence can, the card stays.
- "Command reference" has the ID `reference`, and a third-level heading for each group, with the ID `ref-SECTION`.
- A card that pointed at its old place ("the anatomy below") gets a link.
- Card IDs stay, so a link such as `#files/cmd-ls` still works.

## Order of work

1. `[shape]` commit: the common order, the cards, the headings' place. No sentence is rewritten.
2. `[edit]` commit: the text.
3. `needs` and `summary` last, from the finished text.
4. After an example changes: `python3.12 test/blocks.py CHAPTER --update`.
5. `python3.12 tools/restructure.py facts phase3 HEAD CHAPTER`: every missing or new number, command and limiting word is restored or gets a reason. A section that lost more than 10% of its words is read again.
6. A second agent compares each section with `phase3`.
7. `docs/restructure/changes/UNIT.md`: one line per changed claim (old, new, why).

## Preferred words

Proposed, for Gotti to change at Gate 4.

| Write | Not | Note |
| --- | --- | --- |
| folder | directory | in prose and tables; say once that Unix calls it a directory; "directory" stays in command cards and where a command, an error message or a standard name says it |
| type | kind | for values in a program |
| file name, host name, user name | filename, hostname, username | the command `hostname`, field names and code stay |
| command line (noun), command-line (before a noun) | commandline | |
| option | flag, switch | "flag" is introduced once as the other word |
| parameter (in the definition), argument (in the call) | one for the other | |
| method (of a class), function (otherwise) | | |
| website, email | web site, e-mail | |
| time-out (noun), time out (verb) | timeout | `timeout` stays where it is a name in code |
| licence, artefact, analyse, initialise, colour, behaviour | license (noun), artifact, analyze, initialize, color, behavior | British |
| the glossary name of a term | a second name for it | the other name stands in the glossary entry, such as "time to first byte (TTFB)" |
