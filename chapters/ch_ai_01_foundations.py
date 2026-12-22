from lib import *

blocks = [
    P("A language model reads a sequence of tokens and estimates what token could come next. The application decides which prior text to include, how many tokens to reserve for the answer and where the model runs."),
    CALLOUT('note', 'Measure the actual request', 'The same sentence can consume different numbers of tokens with different model tokenisers. Count with the selected model’s tool before applying a budget.'),
    TABLE(['Term', 'Meaning'], [
        ['LLM', 'Large language model trained to predict tokens in context'],
        ['Model', 'Architecture and learned parameters used for inference'],
        ['Token', 'A unit such as a word fragment, punctuation mark, or byte sequence'],
        ['Context window', 'The capacity shared by request content and generated continuation'],
        ['Open weight', 'Weights are available under stated terms. Code, training data and redistribution terms can differ'],
    ]),
    H2('Teach a predictor with five scraps of text', 'predict'),
    P('Cover the last word of “The kite flies over the …”. Write down three possible endings. If you chose *sea*, what would make you switch to *rooftops*? A mention of a city ten words earlier might be enough. We can build a predictor small enough to inspect and see exactly where it loses that clue.'),
    P('Start with a **bigram** model. For every adjacent pair of words, make a tally in a notebook. To generate a word after `over`, find the page labelled `over` and choose among the entries. Training writes the tallies. Inference reads them. Edit the last line of the training set and predict whether the `over` page will change.'),
    RUN('''
    from collections import Counter, defaultdict

    lines = ["over sea", "over sea", "over town", "over hills", "above town"]
    pages = defaultdict(Counter)
    for line in lines:
        words = line.split()
        for first, second in zip(words, words[1:]):
            pages[first][second] += 1

    counts = pages["over"]
    for word, n in counts.items():
        print(word, n, "/", sum(counts.values()))
    ''', 'sea 2 / 4\ntown 1 / 4\nhills 1 / 4'),
    P('Four pairs begin with `over`. Two end in `sea`, so a frequency estimate gives it half the probability. “The city kite flies over” and “The fishing boat sails over” lead to exactly the same page. Giving this model a longer prompt changes nothing while the last word stays fixed.'),
    CALLOUT('tip', 'Break your predictor', 'Change the lookup to `pages["under"]`. The loop prints nothing. A real system needs a way to assign probability to unfamiliar sequences. One simple fallback is to use the overall word frequencies when the page is empty. What new mistakes might that make?'),
    H3('Make a model you can steer'),
    P('Your notebook can generate a sentence by feeding each choice back into the next lookup. In this tiny text workshop each line is one training sentence. Blank lines are skipped. Choose **kite** first. You should see two possible continuations. Change a single occurrence of `kite turns` to `kite flies`, restart and compare the choices.'),
    WIDGET('aipredict'),
    P('Put the original sentences back. Take the path `kite → flies → over` and pick `sea`. Did that whole sentence occur in the sample? The notebook can stitch together pieces of different examples because it forgets everything except the last word. It can also repeat an exact example. Compare the two behaviours before deciding what “generated” tells you about the source.'),
    CALLOUT('tip', 'Can the notebook get stuck?', 'Add a new line containing `round and round`. Start with round, pick and and come back to round. There is now a choice between continuing and ending the line. This simulator has a length limit too. Those are two distinct ways to stop.'),
    H3('What does training change?'),
    P('A neural language model shares information across contexts through arrays of learned numbers called **weights**. Instead of keeping a separate page for each possible history, it uses the same calculations at many positions. During pretraining a passage supplies its own labels. For a word-sized example, shift the input by one place to see the targets.'),
    ASCII('''
    input       The     kite    flies   over
                 ↓        ↓       ↓       ↓
    target      kite    flies   over    town
    '''),
    P('Imagine the model gives the recorded target `town` a probability of 0.25. Its loss for this position is `−log(0.25)`. Giving the recorded word more probability reduces the loss. Backpropagation finds how this loss changes with each weight. An optimiser combines that information across examples and nudges the weights. Repeat across many batches.'),
    RUN('''
    from math import log2

    for p in [0.25, 0.5, 0.875]:
        print(p, round(-log2(p), 3), "bits")
    ''', '0.25 2.0 bits\n0.5 1.0 bits\n0.875 0.193 bits'),
    P('In bits, doubling the probability of the observed target saves one bit of surprise. Average this cost over unseen targets to compare predictors using the same tokeniser and evaluation text. The same text split into smaller units changes the denominator.'),
    TABLE(['Stage', 'What changes?', 'What you could observe'], [
        ['Pretraining', 'Weights learn regularities from sequences', 'Lower prediction loss on held-out text'],
        ['Instruction tuning', 'More training on examples of desired behaviour', 'A request for a list elicits a list more often'],
        ['Prompting', 'The current input contains a demonstration', 'The next reply imitates its format'],
        ['Retrieval', 'A search adds a selected passage to the input', 'An answer can quote an updated timetable'],
    ]),
    P('Try providing a made-up schedule on one turn. A later reply can repeat the time if the application sends that schedule again. Start a fresh request without the schedule and ask what evidence remains. An app may store history or retrieve a note later. Neither observation by itself demonstrates a weight update.'),
    H3('Train one weight and watch it change'),
    P('Shrink the vocabulary to two outcomes, sea and town. Give sea a probability controlled by one parameter `w`. The sigmoid `1 / (1 + exp(−w))` turns that number into a probability. At zero, the two outcomes are equally likely. Change the training sample below to contain one sea and three towns. Predict which way the weight will move.'),
    RUN('''
    from math import exp

    targets = [1, 1, 1, 0]  # sea = 1, town = 0
    w = 0.0
    for step in range(4):
        p = 1 / (1 + exp(-w))
        gradient = p - sum(targets) / len(targets)
        print(step, round(w, 3), round(p, 3))
        w = w - gradient
    ''', '0 0.0 0.5\n1 0.25 0.562\n2 0.438 0.608\n3 0.58 0.641'),
    P('The three columns show step, weight and probability before the update. For this one-weight model the derivative of average binary cross-entropy with natural logarithms simplifies to predicted probability minus observed frequency. The first gradient is −0.25, so subtracting it raises the weight. Increase the loop count. The probability approaches three quarters and the updates get smaller.'),
    CALLOUT('why', 'Where did the examples go?', 'Two sequences with three ones and one zero give this training loop exactly the same update, regardless of order. The parameter captures a pattern but you cannot reconstruct the order of these four labels from it. Larger models can memorise specific material as well as learning patterns.'),
    H2('Count tokens and map costs', 'tokens'),
    P('Byte-pair encoding starts with small symbols and repeatedly merges selected neighbouring pairs. Tokeniser ranks come from training and vary across models. Count instructions, examples, history and tool results as input. Reserve output capacity first. Pricing commonly quotes a rate per million input, cached input and output tokens. Multiply each count by its applicable rate and add the results.'),
    WIDGET('aitokens'),
    RUN('''
    tokens = list("banana")
    pair = ("a", "n")
    result = []
    i = 0
    while i < len(tokens):
        if tuple(tokens[i:i+2]) == pair:
            result.append("".join(pair))
            i += 2
        else:
            result.append(tokens[i])
            i += 1
    print(result)
    '''),
    H3('Follow the merge ranks by hand'),
    P('Enter `banana` and reset the merges. The first two clicks turn both occurrences of `a n` into `an`. The token list now reads `b | an | an | a`. The next rule makes `ban`. Then `an a` becomes `ana`, and the last rule joins the halves. This lab takes one occurrence per click so you can see ties resolve from the left.'),
    P('The lab starts from characters. Many production tokenisers split text into chunks first and start from bytes. The learned list of merges is fixed during encoding. A token ID is an index in a vocabulary. A larger ID says nothing about the importance or size of its token. Leading spaces, punctuation and the spelling of a name can all change the split.'),
    ANAT('One application builds a request', [
        ('system', 'Rules and role supplied by the application.'),
        ('history', 'Selected prior turns, including earlier model outputs.'),
        ('question', 'The current request from the user.'),
        ('evidence', 'Passages or tool results the model can read this turn.'),
        ('reserve', 'Room set aside for generation. This is a budget entry, not literal input text.'),
    ]),
    P('A chat template serialises roles and boundaries into the model’s expected format. A tool schema can use input capacity even when no tool is ultimately selected. Take an 8,192-token window. Reserve 1,024 for the answer and spend 640 on instructions, 2,200 on history and 328 on the question and framing. That leaves exactly 4,000 for evidence.'),
    RUN('''
    window, reserve = 8192, 1024
    fixed = 640 + 2200 + 328
    room = window - reserve - fixed
    print(room, "available")
    for size in [900, 1100]:
        print(size, "per passage:", room // size, "whole passages")
    ''', '4000 available\n900 per passage: 4 whole passages\n1100 per passage: 3 whole passages'),
    P('A retrieval system could take the highest-ranked passages that fit, deduplicate overlapping paragraphs and keep a source ID for each. Try increasing the reserve to 2,048. Which passage would you drop if the lowest-ranked one contained the only exception to a rule? This is a reason to inspect the evidence the model actually received.'),

    H3('Build the evidence packet one passage at a time'),
    P('Suppose the search index returns three passages costing 1,600, 1,800 and 900 tokens. The following policy accepts the ranked prefix that fits. Stop before the third subtraction. How much space is left?'),
    STEP('Pack retrieved text into a 4,000-token allowance',
         '''
         room = 4000
         kept = 0
         for size in [1600, 1800, 900]:
             if size > room:
                 break
             room -= size
             kept += 1
         print(kept, room)
         ''',
         '''
         let room = 4000;
         let kept = 0;
         for (const size of [1600, 1800, 900]) {
             if (size > room) {
                 break;
             }
             room -= size;
             kept += 1;
         }
         console.log(kept, room);
         ''',
         {4: 'Does the whole passage of {size} tokens fit in {room}?',
          5: 'We cannot include the next ranked passage. Its text stays out of this request.',
          6: 'Charge the passage once. Watch the room counter decrease.',
          'end': 'Two passages fit. The remaining 600 tokens are too few for the third.'}),
    P('A different policy could skip the long passage and look for a shorter one. That can use more space and still make the answer worse. Ask whether the passage carries the fact you need, then inspect its source and date.'),
    H2('How a number comes to stand for a word', 'embedding-space'),
    P('Imagine printing a dictionary on cards, shuffling them and numbering them from zero. Card 41 says “kite”, card 42 says “otherwise” and card 900 says “glider”. What would it mean to subtract 41 from 900? The result tells us how far apart two cards ended up in a drawer. If we shuffled again, the distance would change even though a kite and a glider would still have much in common.'),
    P('A token identifier has this same problem. A model needs a way to calculate with tokens that can express several similarities at once. To see how, forget neural networks for a moment and draw up a survey of sentences. For each object, count how often it occurs near the words “flies”, “string” and “paper”. Here are invented counts from three equally sized samples.'),
    TABLE(['Object', 'flies', 'string', 'paper'], [
        ['kite', '8', '6', '2'],
        ['glider', '8', '0', '3'],
        ['envelope', '0', '0', '9'],
    ]),
    P('Read each row as a point in a room. Walk eight steps east, six steps north and two steps up to reach the kite. Which other point is nearest? Compare the differences one direction at a time. The glider differs by zero, six and one. Squaring and adding gives 37. The envelope differs by eight, six and seven, giving 149. Taking square roots would give distances in steps, but we can already rank them.'),
    H3('What decides the shape of the room?'),
    P('Replace “flies” and “string” with “fold” and “stamp”. We have changed the questions our survey asks. A paper kite might now sit closer to stationery. Similarity depends on what we chose to measure. An embedding learned by a model goes further. Training adjusts the coordinates themselves to help with prediction. Individual directions rarely come with convenient names like those printed over our table.'),
    P('An embedding table with 32,000 vocabulary entries and 512 coordinates per entry holds 16,384,000 numbers. Looking up four tokens selects four rows, including repeats. Moving a row during training can affect every later sentence containing that token. During ordinary inference the table stays fixed. What changes from sentence to sentence is the representation built on top of each row.'),
    H2('Inside a transformer', 'attention'),
    P('Consider “A blue kite flies”. Suppose we want the representation of `kite` to carry information about its colour. A transformer starts with an **embedding**, a row of numbers looked up by token ID. Position information helps distinguish “kite lifts child” from “child lifts kite”. Each layer then gives tokens a way to combine information.'),
    ASCII('''
    token IDs → embedding rows + position information
                         ↓
                masked self-attention  ← earlier positions
                         ↓
                  feed-forward network
                         ↓
                  repeat more layers
                         ↓
             last row → vocabulary scores
    '''),
    P('In one attention head, learned projections of each row produce a **query**, **key** and **value**. A query describes what this position is looking for. Keys are compared with the query. Values carry the information that will be mixed. In scaled dot-product attention the comparison is a sum of pairwise products divided by the square root of the key width.'),
    ANAT('Read one row of attention', [
        ('QKᵀ', 'Compare the query with every key using a dot product.'),
        ('÷ √d', 'Scale the result for a head with key width d.'),
        ('mask', 'Exclude future positions in a causal decoder.'),
        ('softmax', 'Turn the allowed scores into positive shares summing to one.'),
        ('× V', 'Multiply each value by its share and add the results.'),
    ]),
    P('The following head uses a single number for each value. Start on `kite`. Its allowed scores are 0, 2 and 1. Give `blue` a larger score and predict whether the mixed value will move towards 10 or towards 4. Now select `A`. Why can the first row never spread its attention across the rest of the sentence?'),
    WIDGET('aiattention'),
    P('The triangle is the **causal mask**. During training the full passage is available to the computer. Without the mask the model could peek at its answer. During generation the next word has yet to be chosen. The mask gives the training calculation the same constraint.'),
    H3('Reproduce the highlighted row'),
    RUN('''
    from math import exp

    scores = [0, 2, 1]
    values = [0, 10, 4]
    weights = [exp(s - max(scores)) for s in scores]
    shares = [w / sum(weights) for w in weights]
    print([round(x, 3) for x in shares])
    print(round(sum(p * v for p, v in zip(shares, values)), 2))
    ''', '[0.09, 0.665, 0.245]\n7.63'),
    P('Subtracting the same maximum from every score divides each exponential by the same number. The ratio survives and large positive exponents disappear. Try `[1000, 1002, 1001]`. Next set all scores equal. Each value now gets a third of the weight.'),
    P('A real layer combines several heads, mixes their outputs and applies further learned transformations to each position. Residual connections add a path for the previous representation and normalisation controls scale. A bright cell describes one mixing operation. It cannot by itself explain a complete model decision.'),

    H2('How the same token acquires two meanings', 'contextual-meaning'),
    P('Read “The child wound the string around the reel” and “The parser read the string from the file”. Stop as soon as you see “string” in each. Which earlier words let you predict what sort of thing is coming next? How far would you have to look back if the previous word were all you could see?'),
    P('Suppose the spelling and preceding space give exactly the same token in both cases. The lookup returns the same starting row. A contextual representation has to retain enough of that original information to identify the word while picking up clues from its neighbours. We can model one small part of this with two coordinates. Let the first carry evidence for a physical material and the second for program text.'),
    RUN('''
    base = [1, 1]
    for clue in ([4, 0], [0, 4]):
        mixed = [x + 0.75 * y for x, y in zip(base, clue)]
        print(mixed)
    ''', '[4.0, 1.0]\n[1.0, 4.0]'),
    P('Here a head sends three quarters of its attention to a useful clue and the rest to a position whose value is zero. Adding its contribution to the starting row is a small example of a **residual connection**. Set the fraction to zero. Both sentences now give the same result, yet the information we started with survives. If we had simply replaced the row with the contribution, both results would be zero.'),
    H3('Why stack layers?'),
    P('In “The child picked up a reel. It held a length of string”, one position can first gather information connecting “it” to the reel. Another layer can use the enriched representation of “it” when working on “held”. Within one ordinary attention layer the positions read the rows entering that layer. A position cannot read a neighbour’s freshly computed output until a later stage.'),
    P('This also explains a limitation of reading a single coloured attention grid. The row receiving little weight may have passed its information to a different position earlier. Conversely, a position with a large share might contribute a value close to zero. To investigate a proposed explanation, compare outputs after changing a single clue in an otherwise identical sentence. Repeat with several phrasings before generalising.'),
    H2('From a score to the next word', 'sampling'),
    P('The last position produces one raw score, or **logit**, for each possible next token. Softmax appears again, this time across the vocabulary. Greedy decoding keeps the highest score. Sampling lays the probabilities end to end and draws a position on that line. The chosen token goes back into the sequence and the process repeats.'),
    WIDGET('aisample'),
    P('At temperature 1, the first token occupies roughly 66.5% of the strip. A draw of 75% falls in `away`. Move the temperature slider to 0.5. The draw stays put but the first segment grows past it. Dividing logits by a smaller positive temperature makes differences count more. The order of the scores stays the same.'),
    TABLE(['Choice', 'What happens to the candidates?', 'Try it on paper'], [
        ['Greedy', 'Keep the largest logit', 'With 2, 1, 0 always take the first'],
        ['Top-k', 'Keep the k highest scores, then renormalise', 'At k = 2 remove home'],
        ['Top-p', 'Keep a highest-probability prefix reaching mass p, then renormalise', 'At p = 0.8 and temperature 1 keep high and away'],
    ]),
    CALLOUT('warn', 'A plausible completion can be wrong', 'A model may fill in a believable page number for an article it never received. Give it a short passage with numbered lines and ask for a quote and line number. Check the substring against the source. Repeat with a question the passage cannot answer. Score correct abstentions as well as correct quotes.'),
    H3('When does generation end?'),
    P('An end token can indicate a completed turn. Other runs stop because an output limit was reached or the application cancelled a request. A response ending halfway through a JSON object needs a different recovery path from a complete “I don’t know”. Keep that distinction when building the [API adapter](#ai-apis).'),
    H2('Why the most likely first word can lose', 'sequence-scores'),
    P('A forecasting game pays a point only if you guess both words on a hidden card. Sixty of a hundred cards begin with “blue”. The other forty begin with “red”. If the game ended after one word you would pick blue. Now look at the backs of the cards.'),
    TABLE(['First word', 'Second word', 'Share within that colour', 'Cards out of 100'], [
        ['blue', 'kite', '30 / 60', '30'],
        ['blue', 'sky', '30 / 60', '30'],
        ['red', 'kite', '36 / 40', '36'],
        ['red', 'sky', '4 / 40', '4'],
    ]),
    P('The most frequent complete pair is “red kite”. Given red, kite follows nine times out of ten. To recover its share of the whole deck, start with the forty per cent that reached red and take nine tenths of that group. Multiplication works because the second probability already depends on the first choice. Treating the words as independent would give the wrong answer.'),
    P('A decoder choosing the largest score at every step immediately discards both red continuations. Keeping several promising prefixes alive for a while is the idea behind **beam search**. With room for both colours in this game we can examine all four endings. With a large vocabulary even a generous beam throws away most possibilities, and a discarded prefix can still have an excellent ending.'),
    H3('Comparing answers of different lengths'),
    P('Suppose a model assigns 0.5 to “yes” and then 0.9 to stopping. The complete answer scores 0.45. An alternative has 0.5 for “of”, 0.9 for “course” and 0.9 for stopping. Its product is 0.405. Both have locally plausible steps. Adding steps introduces more factors at most one, so deciding how to compare lengths matters.'),
    P('For long sequences software often adds logarithms of probabilities. This preserves the ordering of products and avoids rounding tiny products down to zero. Dividing that sum by length changes the scoring rule. Try it on the two answers. The second has a higher average log probability even though the first has a higher product. Neither calculation tells us whether “yes” is a truthful answer to the question. For that we need evidence outside the scoring rule.'),
    H2('Find a passage before answering', 'retrieval'),
    P('Suppose a club changes the closing time for its kite workshop every winter. Training a model again for each timetable edit would be expensive and difficult to audit. Instead, store each paragraph with a stable ID, retrieve a few likely matches and include their text in the question. This arrangement is called retrieval-augmented generation, or RAG.'),
    ASCII('''
    question → search index → ranked passages
        │                           │
        └─────────→ prompt ←────────┘
                      ↓
               answer + source ID
                      ↓
                verify the quote
    '''),
    P('Start with a search you can inspect. Count distinct words shared with the question and return both the score and the original line. Guess which result will rank first. Then change the question to `winter kite workshop` and inspect the tie.'),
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
    P('On a tie, the code orders by descending ID. That tie-breaker is repeatable and carries no evidence about relevance. Try “When does the cold season session finish?” The meaning is close but word overlap is poor. An embedding search can recover related wording by comparing vectors as in [Data Mining](#datamining/text). It can also confuse opening and closing times.'),
    TABLE(['Observation', 'Inspect first', 'One controlled experiment'], [
        ['The winter row never reaches the prompt', 'Index version, chunk boundaries and top results', 'Search for the exact row ID'],
        ['The right row is present but the answer says 18', 'How the model selected a season', 'Supply just the winter row and ask again'],
        ['The answer says 16 but cites A', 'Whether the citation supports the fact', 'Compare the quoted words with the cited line'],
        ['No row mentions Sundays', 'What the assistant does without evidence', 'Ask a Sunday question and expect a request for more information'],
    ]),
    P('Keep separate scores for finding the right paragraph, answering correctly given that paragraph and attaching a supporting citation. Improving the model might have little effect on an index that still contains last winter’s timetable. The [original retrieval-augmented generation paper](https://arxiv.org/abs/2005.11401) describes a learned retriever and generator. This small example isolates the retrieval step.'),
    H2('Check an open-weight file', 'gguf'),
    P('GGUF packages model tensors and typed key-value metadata. Its header has a magic number, format version, tensor count and metadata count. The metadata can describe architecture and tokenisation. Tensor information records shape, type and offset. Validate lengths and offsets before you read arbitrary data. See [File Formats](#formats) for the same binary-reading habits.'),
    P('Quantisation encodes weights with fewer bits per parameter. The raw estimate is parameters × bits ÷ 8; block scales, tensor alignment, metadata and non-quantised tensors add overhead. During inference leave space for the runtime and the key/value cache, which grows with context length, layer count and model layout. A model can fit on disk and still exceed available RAM or VRAM.'),
    WIDGET('aigguf'),
    H3('Account for the first token and the thousandth'),
    P('During **prefill** the model processes the prompt and builds stored keys and values. During **decode**, a new query can reuse those entries instead of recomputing every earlier key and value. Each generated position adds to the cache. Long prompts can make the wait for the first token noticeable, even when the subsequent text arrives quickly.'),
    RUN('''
    layers, heads, width = 32, 8, 128
    per_token = 2 * layers * heads * width * 2
    for length in (2048, 4096, 8192):
        print(length, per_token * length // 2**20, "MiB")
    ''', '2048 256 MiB\n4096 512 MiB\n8192 1024 MiB'),
    P('The first factor of two counts keys and values. The last counts bytes per stored number. Set the memory lab to 7 billion parameters at 4 bits and a 4,096-token context. Raw weights need 3.5 billion bytes, about 3.26 GiB. Add 0.50 GiB for this cache. Compare that subtotal with two simultaneous independent sequences sharing weights. Which quantity doubles?'),
    H3('Where precision goes'),
    P('A tiny quantiser stores a signed integer and a scale. With a step of 0.25, the number 0.68 rounds to code 3. Reconstruct it as `3 × 0.25 = 0.75`. Large steps make small values indistinguishable. Small steps can force large values to the end of a limited range.'),
    RUN('''
    for step in (0.25, 0.1):
        for w in (0.03, 0.68, 1.6):
            code = max(-8, min(7, round(w / step)))
            print(step, w, code, round(code * step, 2))
    ''', '0.25 0.03 0 0.0\n0.25 0.68 3 0.75\n0.25 1.6 6 1.5\n0.1 0.03 0 0.0\n0.1 0.68 7 0.7\n0.1 1.6 7 0.7'),
    P('With the finer step, 0.68 is closer but 1.6 clips to 0.7. Real formats can assign different scales to blocks, reserve higher precision for selected tensors and pack codes into bytes. Evaluate quality on your own prompts alongside throughput and peak memory.'),
    H2('Practice', 'practice'),
    EX('ai-foundations-ex-sample', 'Pick a token at the boundary', 'py',
       'Given non-negative integer weights with positive total and a ticket from zero up to but excluding that total, return the zero-based token index. A zero-weight token must never win.',
       '''
       def pick(weights, ticket):
           for i, weight in enumerate(weights):
               if ticket < weight:
                   return i
               ticket -= weight

       print([pick([3, 0, 2], i) for i in range(5)])
       ''',
       hints=['Draw the five tickets 0, 1, 2, 3, 4. Cross off the first three before entering the second interval.'],
       why='Using a strict comparison gives intervals a closed left edge and an open right edge. Exactly three tickets select index zero.',
       starter='def pick(weights, ticket):\n    return 0',
       check='assert [pick([3,0,2], i) for i in range(5)] == [0,0,0,2,2]\nassert pick([0,1],0) == 1\nassert pick([1,3,2],3) == 1'),
    EX('ai-foundations-ex-budget', 'Fit a prefix of ranked passages', 'py',
       'Return how many whole passages from the start of sizes fit after subtracting fixed input and reserved output from capacity. Stop at the first one that will not fit. Return zero if the fixed budget is already too large.',
       '''
       def fit(capacity, fixed, reserve, sizes):
           room = capacity - fixed - reserve
           for i, size in enumerate(sizes):
               if size > room:
                   return i
               room -= size
           return len(sizes)
       ''',
       starter='def fit(capacity, fixed, reserve, sizes):\n    return len(sizes)',
       check='assert fit(20,4,6,[6,4,1]) == 2\nassert fit(10,4,2,[5,1]) == 0\nassert fit(10,4,8,[1]) == 0\nassert fit(8,2,3,[3]) == 1\nassert fit(8,2,3,[]) == 0',
       hints=['Start with `capacity - fixed - reserve`. It can be negative.', 'Go through the sizes with `enumerate`. If one does not fit, its index is the answer.'],
       why='Stopping at the first passage that does not fit keeps the ranking intact. Skipping it would fill the space better and might leave out the best source without a word.'),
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
    EX('ai-foundations-ex-gguf', 'Read a little-endian GGUF header', 'py',
       'Read the 24-byte prefix of a little-endian version 3 file. Return version, tensor count and metadata count. Reject a short header, wrong magic or other version.',
       '''
       import struct

       def header(data):
           if len(data) < 24:
               raise ValueError("short header")
           magic, version, tensors, metadata = struct.unpack_from("<4sIQQ", data)
           if magic != b"GGUF" or version != 3:
               raise ValueError("unsupported header")
           return version, tensors, metadata

       print(header(struct.pack("<4sIQQ", b"GGUF", 3, 12, 2)))
       ''',
       starter='def header(data):\n    return 3, 0, 0',
       check='''
       import struct
       assert header(struct.pack("<4sIQQ", b"GGUF", 3, 17, 4)) == (3, 17, 4)
       for bad in (b"GGUF", struct.pack("<4sIQQ", b"ABCD", 3, 1, 1), struct.pack("<4sIQQ", b"GGUF", 2, 1, 1)):
           try:
               header(bad)
           except ValueError:
               continue
           raise AssertionError("accepted invalid prefix")
       ''',
       hints=['The format is `"<4sIQQ"`: four letters, one number of 32 bits, two of 64 bits, the smallest byte first.', 'Check the length before you unpack, otherwise `struct` raises its own error.'],
       why='Three checks before the first number is believed. The counts are used right afterwards to reserve memory, and a damaged or malicious file could ask for a billion entries.'),
    CHECK('ai-foundations-check', 'Check your understanding',
          Q('Can two models tokenise the same text differently?', [('Yes', True), ('Always identically', False)], 'Tokeniser vocabularies and merge ranks differ.'),
          Q('What should you reserve before filling a context window?', [('Space for the answer', True), ('A second copy of the prompt', False)], 'Generated output also occupies context.'),
          Q('What does GGUF contain?', [('Metadata and tensors', True), ('A complete training corpus', False)], 'The weights and metadata support inference.'),
          Q('Why can runtime memory exceed the weight file size?', [('The runtime and KV cache need memory', True), ('File size equals peak RAM', False)], 'The KV cache grows with the context.'),
          Q('Where do the rights to redistribute open weights come from?', [('The licence', True), ('The model name', False)], 'Read the terms of the specific release.')),
    PROJECT('ai-foundations-project', 'Choose a model for a local budget', 'core', 45, ['tokenisation', 'quantisation', 'licences'],
            H3('Set a limit'), P('Choose a machine’s RAM and VRAM limits, a context target and an output reserve. Calculate input capacity.'),
            H3('Compare formats'), P('Compare two quantisation choices, estimate weights and KV cache, then inspect the actual file sizes and licences.'),
            H3('Record a measurement'), P('Run a short local prompt on a model already installed. Compare peak memory and answer length with the estimate.')),
    H2('See it for real: local runtimes', 'real'),
    SH('ollama list\nllama-cli --help'),
    P('Use llama.cpp, Ollama or LM Studio on your own machine. Model families use different prompt templates and terms. The [Claude Help Center](https://support.claude.com/en) describes model access and usage limits. The [Claude model configuration docs](https://code.claude.com/docs/en/model-config) describe model selection for Claude Code.'),
    H2('Reading the original work', 'reading'),
    P('Read section 3.2 of Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762). Match the four boxes of scaled dot-product attention to the calculation above. The original translation model also has an encoder. Our example follows a masked decoder head. [The Annotated Transformer](https://nlp.seas.harvard.edu/annotated-transformer/) puts implementation beside the equations.'),
    P('Trace a different vocabulary in the [Hugging Face BPE lesson](https://huggingface.co/learn/llm-course/en/chapter6/5). Then compare the [Claude context guide](https://platform.claude.com/docs/en/build-with-claude/context-windows) with the [GGUF layout](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md). One describes what a request can include. The other lets you locate counts and tensor descriptors in a file.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Next: [Inside a Transformer](#ai-transformer) opens the model and lets you watch it work. If you only want to use models, continue with [AI APIs](#ai-apis) for requests, usage and streams.'),
]
CHAPTER = chapter('ai-foundations', 'AI Foundations: Models, Tokens and Weights',
                  'Train a tiny predictor, trace attention, sample the next token and size a local model.', 'terraform', 120,
                  ['Distinguish training from inference', 'Trace attention and token selection', 'Budget and verify retrieved evidence', 'Read and size a GGUF file'],
                  blocks, [('language model', 'a model that assigns probabilities to sequences of tokens'),
                           ('RAG', 'retrieval-augmented generation, supplying selected evidence to a generator'),
                           ('context window', 'the token capacity available for a model request and its continuation'),
                           ('temperature', 'a positive divisor on logits that adjusts how concentrated a sampling distribution is'),
                           ('GGUF', 'a binary container with model metadata and tensor descriptions and data'),
                           ('BPE', 'byte-pair encoding, a tokenisation method that merges ranked pairs'),
                           ('embedding', 'a learned row of numbers representing a token before contextual processing'),
                           ('attention', 'a weighted mixture of values based on query and key comparisons'),
                           ('logit', 'an unnormalised score assigned to a possible token'),
                           ('softmax', 'exponentiate scores and divide each by their sum to obtain probabilities'),
                           ('prefill', 'processing the prompt before generating a continuation'),
                           ('quantisation', 'encoding values at reduced precision'),
                           ('KV cache', 'stored attention keys and values for tokens already processed')],
                  part='ai', file='40b-01-ai-foundations.gm')
