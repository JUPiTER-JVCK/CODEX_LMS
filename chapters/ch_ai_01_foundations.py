from lib import *

blocks = [
    P("[Neural Networks from Scratch](#ml-neural) ended with a network that looks at one picture of a fixed size and names it. A sentence has no fixed size, and the next word depends on the others. A language model reads a sequence of tokens and estimates what token could come next. The application decides which prior text to include, how many tokens to reserve for the answer and where the model runs."),
    CALLOUT('note', 'Measure the actual request', 'The same sentence can consume different numbers of tokens with different model tokenisers. Count with the selected model’s tool before applying a budget.'),
    TABLE(['Term', 'Meaning'], [
        ['LLM', 'Large language model trained to predict tokens in context'],
        ['Model', 'Architecture and learned parameters used for inference'],
        ['Token', 'A unit such as a word fragment, punctuation mark, or byte sequence'],
        ['Context window', 'The capacity shared by request content and generated continuation'],
        ['Open weight', 'Weights are available under stated terms. Code, training data and redistribution terms can differ'],
    ]),
    H2('Bigram model: teach a predictor with five scraps of text', 'predict'),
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
    P('Shrink the vocabulary to two outcomes, sea and town. Give sea a probability controlled by one parameter `w`. The [sigmoid](#ml-linear/logistic) `1 / (1 + exp(−w))` turns that number into a probability. At zero, the two outcomes are equally likely. Change the training sample below to contain one sea and three towns. Predict which way the weight will move.'),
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
    H2('Tokens: count them and map costs', 'tokens'),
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
    P('A chat template serialises roles and boundaries into the model’s expected format. A tool schema is a machine-readable description of the input a tool accepts; [AI Agents](#ai-agents/tools) designs them. A tool schema can use input capacity even when no tool is ultimately selected. Take an 8,192-token window. Reserve 1,024 for the answer and spend 640 on instructions, 2,200 on history and 328 on the question and framing. That leaves exactly 4,000 for evidence.'),
    RUN('''
    window, reserve = 8192, 1024
    fixed = 640 + 2200 + 328
    room = window - reserve - fixed
    print(room, "available")
    for size in [900, 1100]:
        print(size, "per passage:", room // size, "whole passages")
    ''', '4000 available\n900 per passage: 4 whole passages\n1100 per passage: 3 whole passages'),
    P('**Retrieval** means that a search picks passages from your documents and puts them into the request. The method is called retrieval-augmented generation, RAG, and [Retrieval](#ai-rag) builds it. Such a system could take the highest-ranked passages that fit, deduplicate overlapping paragraphs and keep a source ID for each. Try increasing the reserve to 2,048. Which passage would you drop if the lowest-ranked one contained the only exception to a rule? This is a reason to inspect the evidence the model actually received.'),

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
    H2('Embeddings: how a number comes to stand for a word', 'embedding-space'),
    P('Imagine printing a dictionary on cards, shuffling them and numbering them from zero. Card 41 says “kite”, card 42 says “otherwise” and card 900 says “glider”. What would it mean to subtract 41 from 900? The result tells us how far apart two cards ended up in a drawer. If we shuffled again, the distance would change even though a kite and a glider would still have much in common.'),
    P('A token identifier has this same problem. A model needs a way to calculate with tokens that can express several similarities at once. To see how, forget neural networks for a moment and draw up a survey of sentences. For each object, count how often it occurs near the words “flies”, “string” and “paper”. Here are invented counts from three equally sized samples.'),
    TABLE(['Object', 'flies', 'string', 'paper'], [
        ['kite', '8', '6', '2'],
        ['glider', '8', '0', '3'],
        ['envelope', '0', '0', '9'],
    ]),
    P('Read each row as a point in a room. Walk eight steps east, six steps north and two steps up to reach the kite. Which other point is nearest? Compare the differences one direction at a time. The glider differs by zero, six and one. Squaring and adding gives 37. The envelope differs by eight, six and seven, giving 149. Taking square roots would give distances in steps, but we can already rank them.'),
    H3('What decides the shape of the room?'),
    P('Replace “flies” and “string” with “fold” and “stamp”. We have changed the questions our survey asks. A paper kite might now sit closer to stationery. Similarity depends on what we chose to measure. A model keeps one row of numbers for every token ID, called its **embedding**. It goes further than our survey, because training adjusts the coordinates themselves to help with prediction. Individual directions rarely come with convenient names like those printed over our table.'),
    P('An embedding table with 32,000 vocabulary entries and 512 coordinates per entry holds 16,384,000 numbers. Looking up four tokens selects four rows, including repeats. Moving a row during training can affect every later sentence containing that token. During ordinary inference the table stays fixed. What changes from sentence to sentence is the representation built on top of each row.'),
    H2('Sampling: from a score to the next word', 'sampling'),
    P('From the last position of its input a model computes one raw score, or **logit**, for each possible next token. [Inside a Transformer](#ai-transformer/path) follows the way there. [Softmax](#ml-linear/logistic) turns these scores into probabilities across the vocabulary that add up to one. Greedy decoding keeps the highest score. Sampling lays the probabilities end to end and draws a position on that line. The chosen token goes back into the sequence and the process repeats.'),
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
    H2('Beam search: why the most likely first word can lose', 'sequence-scores'),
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
    CHECK('ai-foundations-check', 'Check your understanding',
          Q('Can two models tokenise the same text differently?', [('Yes', True), ('Always identically', False)], 'Tokeniser vocabularies and merge ranks differ.'),
          Q('What should you reserve before filling a context window?', [('Space for the answer', True), ('A second copy of the prompt', False)], 'Generated output also occupies context.'),
          Q('Where do the rights to redistribute open weights come from?', [('The licence', True), ('The model name', False)], 'Read the terms of the specific release.')),
    H2('Byte-pair encoding and context windows: reading the original work', 'reading'),
    P('Trace a different vocabulary in the [Hugging Face BPE lesson](https://huggingface.co/learn/llm-course/en/chapter6/5). The [Claude context guide](https://platform.claude.com/docs/en/build-with-claude/context-windows) describes what a request can include. The [Claude Help Center](https://support.claude.com/en) describes model access and usage limits. The [Claude model configuration docs](https://code.claude.com/docs/en/model-config) describe model selection for Claude Code.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Inside a Transformer](#ai-transformer) opens the model and lets you watch it work. If you only want to use models, continue with [AI APIs](#ai-apis) for requests, usage and streams.'),
]
CHAPTER = chapter('ai-foundations', 'AI Foundations: Models, Tokens and Weights',
                  'Train a tiny predictor, count tokens and sample the next one.', 'ml-neural', 70,
                  ['Distinguish training from inference', 'Budget the tokens of a request and its evidence', 'Explain why a token becomes a row of numbers', 'Choose the next token from scores'],
                  blocks, [('language model', 'a model that assigns probabilities to sequences of tokens'),
                           ('context window', 'the token capacity available for a model request and its continuation'),
                           ('temperature', 'a positive divisor on logits that adjusts how concentrated a sampling distribution is'),
                           ('BPE', 'byte-pair encoding, a tokenisation method that merges ranked pairs'),
                           ('embedding', 'a learned row of numbers representing a token before contextual processing'),
                           ('logit', 'an unnormalised score assigned to a possible token')],
                  part='ai', file='40b-01-ai-foundations.gm', level='core',
                  needs=['ml-linear', 'ml-neural', 'datamining'],
                  summary=[
                      'A bigram model tallies adjacent pairs of words. Training writes the tallies. Inference reads them. A longer prompt changes nothing while the last word stays fixed.',
                      'Byte-pair encoding merges neighbouring pairs. A token ID is only an index in a vocabulary. Retrieval puts searched passages into the request.',
                      'An embedding is a learned row of numbers for a token. Softmax turns logits into probabilities that add up to one.',
                      'Temperature, top-k and top-p change which tokens can be drawn. Beam search keeps several prefixes alive, because the most likely first word can lose.',
                      'Inside a Transformer opens a working model and lets you watch it write.',
                  ])
