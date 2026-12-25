from more import *

blocks = [
    P('[Prompts, Structured Output and Context](#ai-context) treated the context as a budget. The documents that belong in that budget are often not in the prompt yet. “How long may I keep the rental car?” The answer is in a PDF on a file server. The model has never seen it. Retraining a model each time a PDF changes would be expensive and hard to audit, and you cannot paste ten thousand PDFs into the prompt. So you search first, paste in the three passages that look most promising, and ask the model to answer from them. This is **retrieval-augmented generation**, RAG. The generation half is easy. This chapter is about the other half, because when such a system gives a wrong answer, the search is usually to blame.'),
    H2('Retrieval pipeline: the whole pipeline', 'pipeline'),
    ASCII('''
    before anybody asks                        for every question

    documents                                  question
       │ clean: text, titles, dates               │
       ▼                                          ├──▶ search by words ───┐
    pieces                                        │                       ├──▶ merge ──▶ rerank ──▶ best 3–8
       │ add title and source                     └──▶ search by meaning ─┘                           │
       ▼                                                                                              ▼
    index: words  +  index: vectors                             prompt: rules + passages + question ──▶ answer
                                                                                                        with sources
    '''),
    P('Each arrow can lose the answer. Work through them from the left, because no later step can bring back what an earlier one dropped. The [original retrieval-augmented generation paper](https://arxiv.org/abs/2005.11401) describes a learned retriever and generator.'),
    H2('Chunking: cut without cutting the answer', 'chunks'),
    P('Documents are cut into pieces for two reasons: a piece about one thing is easier to find than a file about forty, and you pay for everything you paste. Cut too finely and an answer falls into two pieces, neither of which makes sense.'),
    WIDGET('chunker'),
    P('Good cuts follow the document: headings, paragraphs, table rows. Give every piece a stable ID and what it needs to stand alone, above all the title of the document and of the section. “The limit is 30 days” is worthless. “Travel policy › Rental cars › The limit is 30 days (valid from 1 March)” can be found, understood and quoted. Never cut through a table without repeating its header.'),
    H2('BM25 and embeddings: two ways to search', 'search'),
    P('Start with a search you can inspect. Count the distinct words that a piece shares with the question and return both the score and the original line. Guess which line will rank first. Then change the question to `winter kite workshop` and inspect the tie.'),
    RUN('''
    rows = {
        "A": "summer kite workshop closes at 18",
        "B": "winter kite workshop closes at 16",
        "C": "winter kite workshop opens at 10",
    }
    query = set("winter kite workshop closes".split())
    ranked = []
    for key, line in rows.items():
        score = len(query & set(line.split()))
        ranked.append((score, key))
    for score, key in sorted(ranked, reverse=True):
        print(key, score, rows[key])
    ''', 'B 4 winter kite workshop closes at 16\nC 3 winter kite workshop opens at 10\nA 3 summer kite workshop closes at 18'),
    P('On a tie, the code orders by descending ID. That tie-breaker is repeatable and carries no evidence about relevance. Try “When does the cold season session finish?” The meaning is close but the word overlap is poor. Two methods do better than this count: one weighs the words, the other does not need shared words.'),
    P('**Word matching** looks for pieces that contain the words of the question and gives more weight to rare ones. Its standard formula is called BM25 and it is thirty years old. **Embedding search** turns question and pieces into vectors and looks for pieces that point in nearly the same direction, so that “phone” can find “handset”. It compares the vectors as in [Data Mining](#datamining/text), and it can confuse opening and closing times. Try both on twenty real passages. The vectors come from a real model and were computed in advance.'),
    WIDGET('ragbench'),
    TABLE(['Try', 'And find out'], [
        ['“E1024” with k = 1', 'Which method confuses two error codes that differ in the order of two digits?'],
        ['“How do I get my phone online?”', 'Word matching does find a passage, the wrong one, because only that passage contains the word “phone.”'],
        ['“How much parental leave do I get?”', 'Raise the threshold until “Meaning” falls silent. Which good answers did you lose?'],
        ['The table at the bottom for k = 1, 3 and 6', 'What does a larger k buy, and what does it cost?'],
    ]),
    P('On this little collection the embedding wins and the combination does not improve on it. On collections full of part numbers, names and error codes it is the other way round. There is no best method. There is only the best method for your documents and your questions, and you find it with a table like the one at the bottom of the lab.'),
    RUN('''
    from math import log
    from collections import Counter

    pieces = ["the router in the cellar needs a new power supply", "the router was replaced", "please replace the coffee machine", "power the power bank"]
    docs = [p.split() for p in pieces]
    average = sum(map(len, docs)) / len(docs)

    def bm25(question, doc, k1=1.2, b=0.75):
        score, count = 0.0, Counter(doc)
        for word in question.split():
            having = sum(word in d for d in docs)
            rarity = log(1 + (len(docs) - having + 0.5) / (having + 0.5))
            f = count[word]
            score += rarity * f * (k1 + 1) / (f + k1 * (1 - b + b * len(doc) / average))
        return score

    for question in ["the router", "power supply", "power"]:
        ranked = sorted(pieces, key=lambda p: -bm25(question, p.split()))
        print(f"{question!r:15}", [(round(bm25(question, p.split()), 2), p[:22]) for p in ranked[:3]])
    '''),
    P('Read the three factors. **Rarity**: “the” is in every piece and says almost nothing. **Repetition**: the second “power” counts less than the first. **Length**: a long piece contains many words by accident.'),
    H3('Merging two rankings'),
    P('A BM25 score of 5.4 and a similarity of 0.5 cannot be added. Ranks can. **Reciprocal rank fusion** gives each piece 1/(60 + rank) from every list in which it appears, with rank 1 for the first place, and adds up.'),
    EX('airag-ex-rrf', 'Merge two rankings', 'py',
       'Write `fuse(rankings, k=60)`. `rankings` is a list of lists of IDs, best first. Each list gives an ID `1 / (k + rank)`, with rank 1 for the first place. Return all IDs from the highest to the lowest sum. Break ties by ID.',
       '''
       def fuse(rankings, k=60):
           score = {}
           for ranking in rankings:
               for rank, item in enumerate(ranking, 1):
                   score[item] = score.get(item, 0) + 1 / (k + rank)
           return sorted(score, key=lambda i: (-score[i], i))
       ''',
       hints=['An ID that is missing from a list gets nothing from it.', 'Sort by a tuple: negative score first, then the ID.'],
       starter='def fuse(rankings, k=60):\n    return rankings[0]',
       check='assert fuse([["a","b","c"],["b","c","d"]]) == ["b","c","a","d"]\nassert fuse([["x"],["y"]]) == ["x","y"]\nassert fuse([[],["q"]]) == ["q"]\nassert fuse([["a","b"],["b","a"]]) == ["a","b"]',
       why='The scores of two search methods cannot be compared, but their ranks can. The number 60 dampens the first places, so that one method alone cannot decide everything. A result that both find in the middle beats one that only a single method puts first.'),
    H2('Vector search: a million vectors', 'ann'),
    P('Comparing the question with every vector is fine for a hundred thousand pieces. Beyond that, databases build a graph in which every vector is linked to its neighbours, and walk through it towards the question. They may miss the true best match now and then. This is why the technique is called **approximate** nearest-neighbour search.'),
    LAB('vectorsearch', 'Move the question and follow the hops. Lower the number of candidates and watch it settle for a neighbour that is good and not the best.'),
    P('Three warnings. The index inherits the weaknesses of the embedding model: “not covered by the warranty” and “covered by the warranty” lie close together. A filter such as “only documents this person may read” has to be applied inside the search, not afterwards, or the list of results comes back empty. And when you change the embedding model, every vector has to be computed again, because the two spaces have nothing to do with each other.'),
    H2('Reranking: look twice', 'rerank'),
    P('An embedding is made without knowing the question. A **reranker** is a model that reads question and piece together and gives one score. It is much more accurate and much slower. So search quickly for the best fifty and let the reranker choose five. If you can afford one improvement after hybrid search, this is it.'),
    P('Another approach leaves the searching to the model. Give it a search tool and let it try words, read results, and search again. This “agentic” search costs more time and handles questions with several steps, such as “which of our suppliers has the longest notice period?”. For source code, plain text search driven by a model works surprisingly well.'),
    H2('Answers with sources: or not at all', 'answer'),
    P('The prompt in the lab contains two sentences that matter more than they seem: *name the one you used* and *if they do not contain the answer, say so*. Then check in code. Does the cited number exist? Does the quoted sentence occur in that passage? An answer whose source does not support it should not reach the reader.'),
    EX('ai-foundations-ex-cite', 'Verify a verbatim citation', 'py',
       'Given a source dictionary mapping IDs to text, return True only if the ID exists and the supplied quote contains a non-whitespace character and occurs verbatim in that source. Comparison is case-sensitive.',
       '''
       def supports(rows, key, quote):
           return key in rows and bool(quote.strip()) and quote in rows[key]
       ''',
       starter='def supports(rows, key, quote):\n    return key in rows',
       why='A quote can be present yet support a different claim. This first check catches missing sources and invented quotations.',
       check='''
       rows = {"A":"summer closes at 18", "B":"winter closes at 16"}
       assert supports(rows,"B","at 16") is True
       for key, text in [("A","at 16"),("B"," "),("B","Winter"),("C","winter"),("A","")]:
           assert supports(rows,key,text) is False
       ''',
       hints=['`quote.strip()` is empty if the quote consists only of spaces.', '`quote in rows[key]` looks for the literal text. Check first that the ID exists.']),
    TABLE(['Symptom', 'Look at', 'Usual cause', 'One controlled experiment'], [
        ['The right piece is not in the top 50', 'search', 'no title in the piece, wrong language, only one search method', 'Search for the ID of the right piece. Check the version of the index and where the piece was cut.'],
        ['It is in the top 50, not in the top 5', 'ranking', 'no reranker, k too small', 'Keep k and add a reranker, or change the one you have. Compare the position of the right piece before and after.'],
        ['It is in the prompt, and the answer is wrong', 'generation', 'contradicting pieces, old versions, cut table', 'Put only the right piece in the prompt and ask again.'],
        ['The answer is right and the source is wrong', 'citations', 'not checked in code', 'Compare the quoted words with the cited passage, and check that the passage supports the fact.'],
        ['It answers a question the documents do not cover', 'threshold', 'nearest neighbour taken for relevant', 'Ask such a question. The answer should say that the passages do not cover it, or ask for more information.'],
        ['It quotes last year’s rule', 'documents', 'nobody removed the old PDF', 'Search for the rule and read the date or status of every version that comes back.'],
    ]),
    P('The last row is the most common in practice and has nothing to do with AI. Somebody has to own the documents.'),
    H2('Recall and rank: measure the search on its own', 'evaluate'),
    P('Write down thirty real questions and, for each, the piece that answers it. Include some that cannot be answered. Two numbers then tell you most of what you need. **Recall at k**: for how many questions is the right piece among the first k? **Mean reciprocal rank**: how far up is it? Both need no language model, cost nothing, and run in a second after every change.'),
    P('Those numbers judge the search alone. Keep separate scores for finding the right piece, for answering correctly when the prompt holds that piece, and for attaching a source that supports the answer. A better model might do little for an index that still holds last year’s rule.'),
    EX('airag-ex-metrics', 'Recall and reciprocal rank', 'py',
       'Write `evaluate(results, gold, k)`. `results` maps each question to its ranked list of piece IDs, `gold` maps it to the set of IDs that answer it. Return `(recall_at_k, mrr)`. For the reciprocal rank take the first correct piece anywhere in the list, and 0 if there is none.',
       '''
       def evaluate(results, gold, k):
           hits = total = 0
           for question, right in gold.items():
               ranked = results[question]
               hits += any(i in right for i in ranked[:k])
               total += next((1 / n for n, i in enumerate(ranked, 1) if i in right), 0)
           return hits / len(gold), total / len(gold)
       ''',
       hints=['`next(generator, 0)` gives the first value or 0.', 'Rank 1 gives 1, rank 2 gives one half.'],
       starter='def evaluate(results, gold, k):\n    return 1.0, 1.0',
       check='r = {"q1": [4,7,9], "q2": [1,2,3], "q3": [5,6,8]}\ng = {"q1": {7}, "q2": {1,3}, "q3": {99}}\nrec, mrr = evaluate(r, g, 1)\nassert abs(rec - 1/3) < 1e-9 and abs(mrr - (0.5 + 1 + 0)/3) < 1e-9\nassert evaluate(r, g, 2)[0] == 2/3',
       why='Recall says whether the right piece reaches the model at all. If it does not, no prompt will help. The reciprocal rank says how far up it stands, which matters when there is room for only a few pieces.'),
    H2('When retrieval is the wrong tool: do you need this at all?', 'need'),
    UL('If all documents together fit into the context, put them there and use the prompt cache. No search, no lost answers.',
       'If the answer is a number in a database, write a tool with a query. “How many orders last week?” is not a similarity search.',
       'If people already have a good search box, let the model use that one.'),
    H2('Practice', 'practice'),
    CHECK('airag-check', 'Check your understanding',
          Q('Users ask for part numbers such as “KX-2207-B”, and embedding search returns similar-looking parts. What do you add?', [('Word matching', True), ('A larger language model', False), ('More overlap between pieces', False)], 'Exact strings are what BM25 is good at.'),
          Q('The right passage is in the prompt and the answer is still wrong. What do you examine?', [('The generation step', True), ('The index', False)], 'Retrieval did its job. Look for contradictions, unclear instructions or a cut table.'),
          Q('Two documents about the same rule contradict each other. What should the system have?', [('A date or status with every piece, and an owner who removes old versions', True), ('A higher temperature', False)], 'No search method can know which one is valid if the documents do not say.'),
          Q('What does recall at 5 tell you?', [('For how many questions the right piece is among the first five', True), ('How many of the five are relevant', False)], 'The second would be precision.')),
    PROJECT('airag-project', 'Search your own notes', 'intermediate', 90, ['retrieval', 'evaluation', 'SQLite'],
            H3('Build the index'), P('Use the script below on a folder of Markdown files. This book’s `docs/` folder works well if you have none.'),
            H3('Write thirty questions'), P('Write them before you look at any results, in the words you would really use. Note the file and paragraph that answers each. Add five questions without an answer.'),
            H3('Improve one step at a time'), P('Measure recall at 3 and MRR. Then put the heading in front of every paragraph and measure again. Then try only words and only vectors. Keep the change that helps most, and write down by how much.')),
    H2('See it for real: hybrid search in one SQLite file', 'real'),
    P('SQLite has full-text search built in, and the small extension `sqlite-vec` adds vectors. The result is a search engine in a single file, without a server and without sending your notes anywhere. The same twenty passages as in the lab, stored as Markdown, gave the output below.'),
    FILE('search.py', '''
    # python3 -m pip install sentence-transformers sqlite-vec
    import re, sqlite3, sys
    from pathlib import Path

    import sqlite_vec
    from sentence_transformers import SentenceTransformer

    STOP = set("a an and are as at be by can do does for from get how i if in is it me my not of on or our the to was we what when where which who why with you".split())
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")      # 90 MB, runs on the CPU
    db = sqlite3.connect("notes.db")
    db.enable_load_extension(True)
    sqlite_vec.load(db)


    def index(folder):
        db.executescript("""
            DROP TABLE IF EXISTS piece; DROP TABLE IF EXISTS words; DROP TABLE IF EXISTS meaning;
            CREATE TABLE piece(id INTEGER PRIMARY KEY, file TEXT, text TEXT);
            CREATE VIRTUAL TABLE words USING fts5(text, content='piece', content_rowid='id', tokenize='porter');
            CREATE VIRTUAL TABLE meaning USING vec0(id INTEGER PRIMARY KEY, v FLOAT[384] distance_metric=cosine);""")
        rows = [(str(f), p.strip()) for f in sorted(Path(folder).rglob("*.md")) for p in re.split(r"\\n\\s*\\n", f.read_text()) if len(p) > 40]
        db.executemany("INSERT INTO piece(file, text) VALUES (?, ?)", rows)
        db.execute("INSERT INTO words(rowid, text) SELECT id, text FROM piece")
        vectors = model.encode([t for _, t in rows], normalize_embeddings=True)
        db.executemany("INSERT INTO meaning VALUES (?, ?)", [(i, v.tobytes()) for i, v in enumerate(vectors, 1)])
        db.commit()
        print(len(rows), "pieces")


    def search(question, k=3):
        terms = " OR ".join(f'"{w}"' for w in re.findall(r"\\w+", question.lower()) if w not in STOP)
        by_words = [r[0] for r in db.execute("SELECT rowid FROM words WHERE words MATCH ? ORDER BY bm25(words) LIMIT 20", (terms,))]
        q = model.encode(question, normalize_embeddings=True).tobytes()
        by_meaning = [r[0] for r in db.execute("SELECT id FROM meaning WHERE v MATCH ? AND k = 20 ORDER BY distance", (q,))]
        score = {}
        for ranking in (by_words, by_meaning):
            for rank, i in enumerate(ranking, 1):
                score[i] = score.get(i, 0) + 1 / (60 + rank)
        for i in sorted(score, key=score.get, reverse=True)[:k]:
            file, text = db.execute("SELECT file, text FROM piece WHERE id = ?", (i,)).fetchone()
            print(f"{score[i]:.4f}  {file}: {text[:90]}")


    if sys.argv[1] == "index":
        index(sys.argv[2])
    else:
        search(" ".join(sys.argv[1:]))
    '''),
    TERM('''
    $ python3 search.py index notes
    20 pieces
    $ python3 search.py how do I get my phone online
    0.0309  notes/part2.md: When the electricity fails. The battery in the server room carries the switches and the ga
    0.0164  notes/part1.md: Joining the staff wireless. Choose the network HARBOUR-STAFF on your handset or laptop, si
    0.0161  notes/part3.md: Signing in with a second factor. Everybody uses a passkey. If your handset is broken, the
    '''),
    P('It is the ranking you saw in the lab. On a Mac, the Python that ships with Homebrew can load SQLite extensions. The one from python.org may not. The [sqlite-vec documentation](https://alexgarcia.xyz/sqlite-vec/python.html) says what to do then.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [AI Agents](#ai-agents), which decide for themselves when to search.'),
]

CHAPTER = chapter('ai-rag', 'Retrieval: Answer from Your Own Documents',
                  'Find the passage that answers the question, prove that you found it, and know when there is none.', 'ai-context', 80,
                  ['Cut documents without losing answers', 'Combine word matching and embeddings', 'Measure retrieval without a language model', 'Check in code that a quoted source holds the quote', 'Build a hybrid search in one SQLite file'],
                  blocks, [('RAG', 'searching for passages and giving them to a model to answer from'),
                           ('chunk (retrieval)', 'a piece of a document that is indexed and retrieved as a unit'),
                           ('BM25', 'a word-matching score that rewards rare words and discounts length'),
                           ('hybrid search', 'merging the results of word matching and embedding search'),
                           ('reciprocal rank fusion', 'merging rankings by adding 1/(60 + rank), with rank 1 for the first place'),
                           ('reranker', 'a model that scores question and passage together'),
                           ('recall at k', 'the share of questions whose answer is among the first k results')],
                  part='ai', file='40b-022-rag.gm',
                  needs=['ai-context', 'datamining', 'sql'],
                  summary=[
                      'Retrieval-augmented generation searches first, then asks the model to answer from the passages that came back.',
                      'Chunks follow the document. BM25 weighs rare words. Embedding search looks for nearby vectors. Reciprocal rank fusion merges rankings.',
                      'Approximate nearest-neighbour search walks a graph of vectors. A reranker reads the question and the passage together.',
                      'Check in code that a quoted source holds the quote. Recall at k and mean reciprocal rank measure the search without a language model.',
                      'AI Agents decide for themselves when to search.',
                  ])
