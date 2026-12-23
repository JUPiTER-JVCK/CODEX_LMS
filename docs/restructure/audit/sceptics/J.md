# Sceptic, group J

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** datascience, stats, sql, sql-analytics, db-engine, db-tx, distributed, datamining, ml-unsup

**Tested:**

- J1 Order: `datascience` before `stats` (against the plan). J2 `sql/index-order` to `db-engine/plans`. J3 `sql/conditional-write` to `db-tx/patterns`. J4 Window functions: home `sql/windows`, `sql-analytics/windows` shrinks. J5 `datamining/word-weighting` merges into `datamining/text`. J6 k-means: home `datamining`. J7 Saga: home `distributed/saga`.

**Result:**

**J1** KEEP. Section 4, part 7, Analysis: `datascience`, `stats`, `datamining`, `data-stream`. The plan gives no reason for the swap. `stats/sampling` uses "the standard deviation of the population"; `datascience/distribution` introduces it. `stats/tests`: the bootstrap "is explained in [Data Science]". `db-tx` closes with "What do they say?", which `datascience` answers. Against it: `datascience/groups` mentions "sampling uncertainty", but it is understandable there.
Not listed: `sql`'s closing ("continue with [exploratory analysis](#datascience)") also expects this order. Rerun `concepts`, because it reads the order from the plan.

**J2** CHANGE. Home `db-engine/plans`. `sql/index-order` moves in after "An index that contains the answer", not before "Four ways": its second query relies on an index that "contains all the values the query needs". Its last paragraph merges into "Why not index everything?". `sql/plans` stays untrimmed: its covering-index text is one sentence needed to read the plan. Deciding words: "An ordinary multi-column B-tree index follows this principle", before `btree`.
Not listed: "Three devices make an excellent example" means the `sql` fixture, so name it; `db-engine`'s labs use `events`. Redirect for `sql/index-order`.

**J3** CHANGE. Home `db-tx/patterns`. Moves in from `sql/conditional-write`: "Receiving no database error is insufficient evidence…", empty desk against unknown ID, and "Where does the receipt fit?". The rest and the lab become `merged`. No leftover section in `sql`: one linking sentence at the end of "Rehearse an update", which already teaches the pattern ("The extra condition in the update prevents…", "inspect the affected count"). The `flights` table has the same CHECK, so the trial without `AND free > 0` works there (run: constraint failed).
Not listed: redirects for both headings; "technician", "ports" and "sequential rehearsal" must fit the seat story.

**J4** CHANGE. Home `sql/windows`. The two sentences "The part in `OVER (…)` says which rows are visible. `PARTITION BY` splits them…" move there from `sql-analytics/windows`. The latter keeps its first two sentences, the short form `ROWS n PRECEDING` and a link; labs and table stay. The trim as proposed would lose something: `sql/windows` says only "the site chooses a partition, the day positions a row" and never says in words what the keywords do.
Not listed: `sql/query` explains windows in a sentence before `sql/windows`; link it.

**J5** CHANGE. `datamining/word-weighting` becomes a subsection of `datamining/text`, before "Which terms deserve a vote?". Same ID, whole text kept, nothing merged or deleted, so no redirect and no `merged` line. It gives the right order: a word in every note gets "log of one, or zero", and only then "The smoothed inverse document frequency gives that word weight one". Moving it before `text` would be simpler, but it speaks of "the finished vector" and a "coordinate system", which `text` introduces.
Not listed: one bridging sentence on why smoothing turns zero into one.

**J6** CHANGE. No row in section 5. Home `datamining/groups` and `/initial-centres`. In `ml-unsup/kmeans` only the opening is condensed in Phase 4, to two sentences and a link that still name all four steps, because the program below is exactly that loop and web and servers lie in between. Rings, habits, program and bend stay.
Not listed: the only glossary entry "k-means" stands in `ml-unsup`; Task 3.5 gives it to `datamining`. For errata: the text says "total distance", the program computes "total squared distance" (inertia).

**J7** CHANGE. No row in section 5, nothing moves. Home `distributed/saga`. The last paragraph of `db-tx/distributed` becomes two sentences with the link `#distributed/saga` instead of `#distributed`. Both must keep the refund example and "the design has to say what a customer sees in that moment": `distributed/saga` says only "That has to be acceptable". The saga is needed there as the answer to "They hold their locks and wait". Two-phase commit stays at home in `db-tx`.
Not listed: the only glossary entry "saga" stands in `db-tx`; Task 3.5 gives it to `distributed`.
