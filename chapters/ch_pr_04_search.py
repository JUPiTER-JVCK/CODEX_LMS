from buildkit import *

blocks = [
    P('You wrote it down somewhere. How much water goes into the pizza dough, what the plumber replaced, which command brings back a deleted branch. If you remember the exact words, `grep` finds it. If you do not, you need what a search engine does: rare words count more, long texts have no advantage, “baking” also finds “baked”, and a typing mistake is not the end. In this project you build one for your own notes, in one Python file without any library.'),
    TERM('''
    $ python3 notes.py ~/notes bread too sour
      8.0  Sourdough bread  (bread/sourdough.md)
           half hour, four times. If the bread tastes too sour, let the dough rise warmer and shorter. A cold night in …
      2.3  Compost  (garden/compost.md)
           (kitchen, grass). If it smells, it is too wet: add cardboard and turn it. No meat, no cooked food, because of …
    $ python3 notes.py ~/notes sourdugh bred
    nothing found. Did you mean: sourdough bread?
    '''),
    TABLE(['You need', 'Details'], [
        ['Time', 'two evenings'],
        ['Chapters', '[Python Data Structures](#py-data), [Files and Regular Expressions](#py-files), [Data Structures](#structures), [Algorithms: Eight Ideas That Keep Coming Back](#algorithms); for the page [The DOM](#dom)'],
        ['Tools', 'Python; nothing to install'],
        ['You practise', 'an inverted index, ranking, measuring quality, a small web server'],
    ]),
    KIT('search', 'The program, its tests, eighteen example notes, and twenty questions with their right answers.', 'Search engine'),
    H2('The inverted index: turn the book round', 'index'),
    P('To search 10,000 texts for a word you could read them all each time. A search engine reads them **once** and then keeps a register like the one at the end of a textbook: for each word the list of places where it occurs. This is an **inverted index**, and in Python it is a dictionary of dictionaries.'),
    RUN('''
    from collections import defaultdict

    NOTES = {"pizza": "600 g flour, 390 g water, 15 g salt", "tomatoes": "water the soil and never the leaves",
             "burns": "cool with running water, no ice", "bread": "500 g flour, 350 g water, 100 g starter"}
    index = defaultdict(dict)
    for name, text in NOTES.items():
        for word in text.replace(",", "").split():
            index[word][name] = index[word].get(name, 0) + 1

    for word in ["water", "flour", "ice"]:
        print(f"{word:6} -> {index[word]}")
    print("both flour and starter:", index["flour"].keys() & index["starter"].keys())
    '''),
    H2('Stemming: what is a word?', 'words'),
    P('“Café”, “cafe” and “CAFÉ” should be the same, and “baking” and “baked” as well. So each word goes through three stations: lower case, no accents, no ending. Cutting off endings is called **stemming**. The function here is crude. It makes `leav` out of “leaves” and does not know that “leaf” belongs to it. That does no harm as long as the same thing happens to the question as to the text.'),
    SRC('search', 'notes.py', 'def stem(word)', "    return word[:-1]", 'notes.py (part)'),
    P('Words such as “the” and “and” occur everywhere and say nothing. They are left out.'),
    H2('BM25: which one is first?', 'ranking'),
    P('Finding is easy. **Sorting** is the art. Three observations are enough for a formula that has been hard to beat since 1994.'),
    OL('A rare word says more than a common one. In the search “water granite”, “granite” decides.',
       'Five occurrences are better than one, but not five times as good. After a few, nothing more is gained.',
       'A long text contains more words simply because it is long. That must not be an advantage.'),
    P('The formula is called **BM25**. Move through it slowly. `n` is the number of occurrences, `length` the length compared with the average.'),
    RUN('''
    from math import log

    def bm25(n, length, docs, containing, k=1.2, b=0.75):
        rare = log(1 + (docs - containing + 0.5) / (containing + 0.5))
        return rare * n * (k + 1) / (n + k * (1 - b + b * length))

    print("how often        ", [round(bm25(n, 1, 1000, 10), 1) for n in (1, 2, 5, 20, 100)])
    print("how long the text", [round(bm25(1, x, 1000, 10), 1) for x in (0.2, 1, 3, 10)])
    print("how common       ", [round(bm25(1, 1, 1000, c), 1) for c in (1, 10, 100, 900)])
    '''),
    EX('prsearch-ex-rank', 'Rank by hand', 'py',
       'Write `search(docs, query)`. `docs` is a dictionary from name to text. Split both at spaces after converting to lower case. Add up BM25 over the different words of the query (k = 1.2, b = 0.75). Return the names of all texts with at least one of the words, best first, and in alphabetical order if they are equal.',
       '''
       from collections import Counter
       from math import log

       def search(docs, query):
           counts = {name: Counter(text.lower().split()) for name, text in docs.items()}
           average = sum(c.total() for c in counts.values()) / max(1, len(counts))
           scores = Counter()
           for word in set(query.lower().split()):
               containing = [name for name, c in counts.items() if word in c]
               rare = log(1 + (len(docs) - len(containing) + 0.5) / (len(containing) + 0.5))
               for name in containing:
                   n, length = counts[name][word], counts[name].total() / average
                   scores[name] += rare * n * 2.2 / (n + 1.2 * (0.25 + 0.75 * length))
           return sorted(scores, key=lambda name: (-scores[name], name))
       ''',
       hints=['Count the words of every text first with a Counter.', 'The rarity is computed once per word, the rest per word and text.'],
       starter='def search(docs, query):\n    words = query.lower().split()\n    return sorted(name for name, text in docs.items() if any(w in text.lower().split() for w in words))',
       check='D = {"a": "water water water water water", "b": "granite and water", "c": "water", "d": "water", "e": "slate " * 40 + "granite"}\nr = search(D, "Granite water")\nassert r[0] == "b" and set(r) == set(D), r\nassert search(D, "granite") == ["b", "e"], "the short text first"\nassert search(D, "marble") == [] and search({}, "x") == []\nassert search({"x": "a", "w": "a"}, "a a") == ["w", "x"]',
       why='Rare words count more, repeats count less and less, long texts get no bonus for their length. Three ideas in one formula of 1994, and it still beats many newer methods when the words of the question occur in the text.'),
    H2('Show why', 'snippet'),
    P('A list of file names helps little. A stretch of text with the words marked shows at once whether it is the right place. The program looks for the window of 160 characters that contains the most **different** words of the query. For that the index must know where in the original the words were. This is why `plain` removes accents letter by letter instead of in the whole text: every position stays the same.'),
    H2('How good is it?', 'measure'),
    P('“Works fine” is not a measurement. Write down twenty questions as you would really ask them, and next to each the right note. Then let the computer count.'),
    SRC('search', 'evaluate.py'),
    TERM('''
    $ python3 evaluate.py
    'no internet': home/router.md is at place 3, first is health/first-aid.md
    first place 19/20, mean reciprocal rank 0.97
    '''),
    P('Interesting! The question was “no internet”, and the note on first aid came first, because it says “**no** ice, **no** butter”. For somebody without internet that is little help. The quick fix is obvious, namely adding “no” to the words that are left out. But then somebody can no longer search for “no butter”. Every such change needs the other nineteen questions as a safeguard. Without them you repair one thing, break two, and do not notice.'),
    P('The **mean reciprocal rank** counts 1 for first place, 1/2 for second, 1/3 for third. It is the same method with which [retrieval for language models](#ai-rag) is judged.'),
    H2('A page for it', 'page'),
    P('A web server for a single person needs few lines. The page asks after every letter, and that has a trap. The answer to “to” may arrive after the answer to “tomato”, and then the wrong one stays. So each question gets a number, and late answers are thrown away.'),
    SRC('search', 'notes.py', 'q.oninput = async', '  say.textContent', 'notes.py (part): the page asks'),
    CALLOUT('warn', 'Your notes stay with you', 'The server listens on `127.0.0.1`, that is, only for programs on this computer. And the page writes text with `textContent`. A note may contain `<script>`, and it must appear as text, not run. Why that matters is explained in [The Browser’s Defences](#sec-web/injection).'),
    H2('Build it', 'build'),
    PROJECT('prsearch-project', 'Search your own notes', 'intermediate', 150, ['Python', 'information retrieval', 'evaluation', 'web'],
            H3('Index', 'step-index'), P('Read all `.md` files in a folder and build the index. Print the ten most frequent words. Which of them say nothing?'),
            H3('Rank'), P('Add BM25. Search your own notes for something you recently could not find.'),
            H3('Twenty questions'), P('Write your own `questions.tsv` before you change anything else. Note the result.'),
            H3('Improve'), P('Add stemming, then the extra weight for titles. Measure after each step. Keep only what helps.'),
            H3('Snippets and suggestions'), P('Show the best passage. For words that occur nowhere, suggest the nearest one by [edit distance](#algorithms/greedy).'),
            H3('A page'), P('Add the server. Type quickly and look at the Network pane: how many questions are sent, how many answers are used?')),
    H2('How far does it carry?', 'limits'),
    TABLE(['10,000 notes of 200 words', 'This program', 'SQLite with FTS5'], [
        ['Reading everything in', '11.3 s', '0.6 s'],
        ['One search', '8 ms', '6 ms'],
        ['Lines of code', 'about 90', '3'],
    ]),
    P('Measured on the machine on which this book is built. Searching is on a par, reading in is eighteen times slower, because Python does it word by word. For real use you would take FTS5, which every Python already contains:'),
    CODE('sql', '''
    CREATE VIRTUAL TABLE notes USING fts5(title, body, tokenize = 'porter unicode61');
    SELECT title, snippet(notes, 1, '[', ']', '…', 12) FROM notes WHERE notes MATCH 'sour bread' ORDER BY bm25(notes, 3.0, 1.0) LIMIT 5;
    '''),
    P('`porter` is the stemming, `bm25` the formula, `3.0` the weight of the title. You know what each word means, because you have built it.'),
    H2('Make it yours', 'yours'),
    UL('**Meaning instead of words**: add embeddings as in [Retrieval](#ai-rag) and combine both rankings. Does your number rise?',
       '**More sources**: PDF files with `pdftotext`, mails, bookmarks, the history of your shell.',
       '**“Exact phrase”**: store the positions of the words, and require that they follow one another.',
       '**A key**: let Raycast or a macOS shortcut open the page with ⌥ space.'),
    H2('Practice', 'practice'),
    CHECK('prsearch-check', 'Check your understanding',
          Q('What does an inverted index store?', [('For every word the texts in which it occurs', True), ('For every text its words', False)], 'That is why it is called inverted.'),
          Q('You improve the search for one question. What do you do before you keep the change?', [('Run all twenty questions again', True), ('Try it with another question of the same kind', False)], 'Only the whole set shows what broke.'),
          Q('Why does the question have to go through the same stemming as the text?', [('Otherwise the cut words would not match', True), ('To save time', False)], '`bak` is found only by `bak`.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The standard textbook [Introduction to Information Retrieval](https://nlp.stanford.edu/IR-book/) is free to read online. The [documentation of FTS5](https://www.sqlite.org/fts5.html) describes everything SQLite can do. Next project: [One Question, Real Data](#pr-climate).'),
]

CHAPTER = chapter('pr-search', 'B04: A Search Engine for Your Notes',
                  'An index, a formula from 1994, and twenty questions that tell you whether it is any good.', 'pr-dns', 150,
                  ['Build an inverted index', 'Rank with BM25', 'Measure the quality of a search', 'Offer it as a small web page'],
                  blocks, [('inverted index', 'a register that lists for every word the texts containing it'),
                           ('stemming', 'cutting off endings so that forms of a word match'),
                           ('mean reciprocal rank', 'the average of 1 divided by the place of the right answer'),
                           ('snippet', 'the passage shown with a hit')],
                  part='proj', file='43p-1-04-search.gm', section=SECTION,
                  needs=['py-data', 'py-files', 'structures'],
                  summary=[
                      'An inverted index lists, for every word, the texts in which it occurs. The search engine reads the notes once and then looks in that register.',
                      'Stemming cuts off endings so that baking and baked match. The question goes through the same stemming as the text.',
                      'BM25 ranks the hits: a rare word counts more, repeats count less and less, and a long text gets no bonus for its length.',
                      'Twenty questions with their right notes measure the search. A change that repairs one question can break two others.',
                      'A small web page asks after every letter. Late answers are thrown away, and notes are written as text.',
                  ])
