from more import *

blocks = [
    P('[AI Foundations](#ai-foundations) trained a tiny predictor, counted tokens and sampled the next one. Large language models are usually described from the outside: they write, they answer, they are wrong with great confidence. This chapter opens one. It is small, it was trained on the text of this book, and it runs in this page. Its parts are the same as in models a million times larger, so whatever you see it do, they do too, only better.'),
    H2('A small model: one you can hold in your hand', 'open'),
    P('Type a beginning and press **Add one token** a few times. Then press **Write**. The model proposes a probability for each of its 512 tokens, one is drawn, it is added to the text, and everything starts again. That loop is all that “generating” means.'),
    WIDGET('tinygpt', prompt='The router sends the packet to'),
    TABLE(['Do this', 'And look at'], [
        ['Set the temperature to 0 and press Write', 'It always takes the top token, and soon runs in circles.'],
        ['Set the temperature to 2', 'Rare tokens get their chance, and words fall apart.'],
        ['Set top-k to 1, then to 5', 'Which bars are struck through?'],
        ['Click an early token in the strip', 'It can only look at tokens before it.'],
        ['Type half a word, such as `The addr`', 'How sure is it of the rest?'],
    ]),
    P('It writes words, commas and half-sentences that sound like this book, and it has no idea what it is saying. About 400,000 weights are enough for the sound of a language. They are not enough for its meaning.'),
    H2('Tokens and scores: from text to numbers and back', 'path'),
    ASCII('''
    "The router"
         │  tokenizer                       split into pieces, look up a number for each
         ▼
      The · ␣r · ou · ter                   four tokens, four numbers between 0 and 511
         │  embedding table  512 × 96       each number becomes a row of 96 values
         │  + position table 128 × 96       plus a row that says “I am third”
         ▼
      ┌───────────────────────────────┐
      │ attention:  look at others    │ ─┐
      │ + add the result to the input │  │  one block, repeated 3 times
      │ MLP:        think it over     │  │
      │ + add the result to the input │ ─┘
      └───────────────────────────────┘
         │  compare with every row of the embedding table
         ▼
      512 scores ──softmax──▶ 512 probabilities ──draw──▶ next token
    '''),
    P('The rows of 96 values are the working memory. Every block reads them, computes something, and **adds** its result. Nothing is ever erased, only added to. You can therefore stop after any layer and ask what the model would answer now. The table “The guess after each layer” in the lab does that. Before the first block the best guess is the last token itself, which is all it knows. With each block the guess gets better.'),
    H3('Count the weights yourself'),
    P('“Seven billion parameters” sounds mysterious until you have counted some. A block has a table for queries, keys and values, one for mixing the heads, and two for the MLP, a small network that works on one position and is four times as wide as the rest. Queries, keys and values are explained under attention below.'),
    RUN('''
    def weights(vocabulary, width, layers, context):
        dense = lambda a, b: a * b + b                    # a weight for every pair, one offset per output
        block = (2 * 2 * width                            # two normalisations: a scale and an offset each
                 + dense(width, 3 * width)                # queries, keys, values
                 + dense(width, width)                    # mix the heads
                 + dense(width, 4 * width) + dense(4 * width, width))
        return vocabulary * width + context * width + layers * block + 2 * width

    print(f"this page   {weights(512, 96, 3, 128):>16,}")
    print(f"GPT-2 small {weights(50257, 768, 12, 1024):>16,}")
    print(f"GPT-3       {weights(50257, 12288, 96, 2048):>16,}")
    '''),
    P('One formula, three models, and the numbers match the published ones. Notice how the width counts twice: doubling it makes the model four times as large.'),
    H2('Embeddings: words are places', 'embeddings'),
    P('The embedding table starts out random. Training moves its rows, and tokens that appear in similar company end up in similar places. Directions acquire meaning as well. The step from *man* to *king* is roughly the step from *woman* to *queen*.'),
    LAB('word2vec', 'Choose an analogy and follow the arrows. The answer is the nearest word to where you land, and it is rarely an exact hit.'),
    P('Such regularities come from the texts, with everything the texts contain. An embedding trained on old newspapers learns that nurses are women and engineers are men, because that is how the newspapers wrote.'),
    H2('Attention: looking at the others', 'attention'),
    P('What does “it” refer to? What kind of bank is this? A token cannot know from its own row. **Attention** lets it collect information from other tokens. In this lab a token can collect information from every token; a causal decoder later uses only earlier tokens. Each token sends out a question (query). Each token also offers a label (key) and some content (value). The better a label fits the question, the more of that content flows in.'),
    P('In one attention head, learned projections of each row produce all three. The fit between a query and a key is the sum of their pairwise products, divided by the square root of the key width, which is the number of values in a key. This is **scaled dot-product attention**.'),
    ANAT('Read one row of attention', [
        ('QKᵀ', 'Compare the query with every key using a dot product.'),
        ('÷ √d', 'Scale the result for a head with key width d.'),
        ('mask', 'Exclude future positions in a causal decoder.'),
        ('softmax', 'Turn the allowed scores into positive shares summing to one.'),
        ('× V', 'Multiply each value by its share and add the results.'),
    ]),
    LAB('attention', 'Choose “bank” and see it divide its attention between water and money. Then choose “river” and compare.'),
    P('The next head is invented and small enough to follow row by row. Its sentence is “A blue kite flies”, `kite` should learn its colour, and each value is a single number. Start on `kite`. Its allowed scores are 0, 2 and 1. Give `blue` a larger score and predict whether the mixed value will move towards 10 or towards 4. Now select `A`. Why can the first row never spread its attention across the rest of the sentence?'),
    WIDGET('aiattention'),
    P('The dashes form a triangle, the **causal mask**. During training the full passage is available to the computer. Without the mask the model could peek at its answer. During generation the next word has yet to be chosen. The mask gives the training calculation the same constraint. The program below builds a head of its own for three tokens.'),
    RUN('''
    from math import exp, sqrt

    def attention(queries, keys, values):
        out, weights = [], []
        for t, q in enumerate(queries):
            fit = [sum(a * b for a, b in zip(q, k)) / sqrt(len(q)) for k in keys[:t + 1]]     # only up to itself
            top = max(fit)
            w = [exp(f - top) for f in fit]
            w = [x / sum(w) for x in w]
            weights.append([round(x, 2) for x in w])
            out.append([round(sum(x * v[d] for x, v in zip(w, values)), 2) for d in range(len(values[0]))])
        return out, weights

    words   = ["blue", "kite", "it"]
    queries = [[1, 0], [1, 0], [0, 4]]        # "it" looks for a thing, not for a property
    keys    = [[1, 0], [0, 1], [0, 0]]        # "kite" says: I am a thing
    values  = [[9, 0], [0, 9], [0, 0]]
    out, weights = attention(queries, keys, values)
    for word, w, o in zip(words, weights, out):
        print(f"{word:5} looks at {w}  and receives {o}")
    '''),
    P('`keys[:t + 1]` is that mask in code: no peeking at the future. `top` is the largest score. Subtracting it before `exp` divides every exponential by the same number, so the shares stay the same and large positive exponents disappear. Scores of 1000, 1002 and 1001 give the same shares as 0, 2 and 1. Set every query to `[0, 0]`, run it again and read the row of `it`: each value gets a third of the weight.'),
    P('A model has several such heads in every layer, each with its own idea of what to look for. A real layer combines their outputs and then works on each position on its own. Residual connections add each result to the row that came in, and normalisation controls its scale. In the [model in this page](#ai-transformer/open), look for a head that always reads the previous token and one that likes the start of the sentence. Nobody programmed either of them.'),
    CALLOUT('warn', 'Attention is not an explanation', 'It is tempting to read the coloured grid as the model’s reasons. It shows where one head read from in one step. Information may have moved there earlier, and a strongly watched token may contribute nothing. To find out whether something mattered, remove it and see if the answer changes.'),
    H2('Contextual meaning: how the same token acquires two meanings', 'contextual-meaning'),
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
    P('To test an explanation that a coloured grid suggests, change a single clue in an otherwise identical sentence and compare the outputs. Repeat with several phrasings before you generalise.'),
    H2('Position: where am I?', 'position'),
    P('Attention sees a set, not a sequence. Without further help “dog bites man” and “man bites dog” contain the same tokens with the same connections.'),
    RUN('''
    rows = {"dog": (1, 0), "bites": (0, 1), "man": (1, 1)}
    def last_sees(sentence, place=lambda t: 0):
        words = sentence.split()
        return sorted((rows[w][0] + place(t), rows[w][1]) for t, w in enumerate(words))

    print("without positions:", last_sees("dog bites man") == last_sees("man bites dog"), "(looks the same)")
    print("with positions:   ", last_sees("dog bites man", lambda t: t / 10) == last_sees("man bites dog", lambda t: t / 10))
    '''),
    P('Our small model adds a learned row for each position, which is why it cannot read more than 128 tokens: there is no row 129. Newer models turn the queries and keys by an angle that depends on the position, so that what matters is the distance between two tokens. This is called **rotary position embedding**, RoPE, and it stretches to very long texts.'),
    H2('Training: how it learned', 'training'),
    P('Nobody told the model any grammar. It saw text and was asked, at every position, for the next token. Its **loss** is the average surprise, the negative logarithm of the probability it gave to the token that really came. Move along the curve and read what it wrote at each stage.'),
    WIDGET('gptloss'),
    P('First it learns which tokens are common. Then pairs, then word endings, then commas and capitals, then phrases. The orange curve uses chapters the model never trained on. A gap opens between the two and keeps growing. The gap is what the model has learned by heart instead of learned to do. Large models keep it small by reading far more text than they could memorise.'),
    P('The third tile turns the loss into something you can picture. “1 in 20” means that the model is, on average, as unsure as if it had to choose among 20 equally likely tokens. This number is called **perplexity**. At the start it is about 512, one for every token in the vocabulary: pure ignorance.'),
    H2('Transformer design since 2017: what has changed', 'today'),
    TABLE(['Part', 'The original design', 'Common today', 'Reason'], [
        ['Position', 'fixed sine waves added to the input', 'rotary embeddings inside attention', 'longer texts, relative distance'],
        ['Normalisation', 'after each part', 'before each part, and simpler (RMSNorm)', 'deep stacks train more calmly'],
        ['MLP', 'ReLU', 'a gated variant such as SwiGLU', 'a little better for the same size'],
        ['Attention heads', 'each has its own keys and values', 'several share them (grouped-query)', 'less memory while generating'],
        ['Layers', 'every weight used for every token', 'experts, of which a few are used', 'more knowledge at the same speed'],
        ['Context', 'a model width of 512; a 512-token context limit came with later models such as BERT', '100,000 to over a million', 'whole books and code bases'],
    ]),
    LAB('moe', 'Choose a token and see which experts wake up. Then look at the skewed router: one expert has a queue and the others are idle.'),
    P('RMSNorm is a simpler normalisation: it rescales a row by its root-mean-square. SwiGLU is a gated MLP that multiplies two projections. Grouped-query attention lets several heads share one set of keys and values, which uses less memory while generating. Those stored keys and values are the key-value cache, explained in [Running Models](#ai-inference/cache).'),
    P('The outline has stayed the same for almost a decade. What grew are the data, the computing power, and the training that comes afterwards, which is the subject of [Training and Fine-Tuning](#ai-train).'),
    H2('Reasoning models: thinking before answering', 'reasoning'),
    P('A model computes the same amount for every token, whether the question is “2 + 2” or a proof. The only way to spend more effort on a hard question is to write more tokens. **Reasoning models** are trained to do so: they first write a long private draft, in which they try, check and start again, and then the answer. That is why they are better at mathematics and code, slower, and more expensive, and why many APIs have a setting for effort.'),
    P('A practical note. You will read everywhere that `temperature: 0` makes answers repeatable. It makes the choice of token predictable. The scores themselves can differ slightly from run to run on parallel hardware, and several current APIs no longer accept a temperature at all. Build your tests so that they survive a different wording.'),
    H2('Practice', 'practice'),
    EX('aitf-ex-attention', 'One head of attention', 'py',
       'Write `attend(scores)`. `scores[t][s]` says how well the query of token t fits the key of token s, for all pairs. Return the table of weights: softmax over the allowed positions `s <= t`, and exactly 0 for the future. Rows must have full length.',
       '''
       from math import exp

       def attend(scores):
           table = []
           for t, row in enumerate(scores):
               allowed = row[:t + 1]
               top = max(allowed)
               parts = [exp(x - top) for x in allowed]
               total = sum(parts)
               table.append([p / total for p in parts] + [0.0] * (len(row) - t - 1))
           return table
       ''',
       hints=['Cut the row after position t before you do anything else.', 'Subtract the largest score before `exp`.'],
       starter='from math import exp\n\ndef attend(scores):\n    return [[exp(x) / sum(map(exp, row)) for x in row] for row in scores]',
       check='''
       w = attend([[5, 9, 9], [1, 1, 9], [0, 0, 0]])
       assert w[0] == [1.0, 0.0, 0.0], "the first token can only see itself"
       assert w[1] == [0.5, 0.5, 0.0]
       assert all(abs(sum(r) - 1) < 1e-9 for r in w) and abs(w[2][1] - 1/3) < 1e-9
       assert attend([[1000.0]]) == [[1.0]]
       ''',
       why='The mask is applied before the softmax and not after it. If you deleted the future afterwards, the rest would no longer add up to 1, and the token would already have “seen” something through the common sum.'),
    EX('aitf-ex-perplexity', 'How surprised is it?', 'py',
       'A model gave these probabilities to the tokens that really came. Write `perplexity(ps)`: e to the power of the average of −log(p). A perfect model scores 1.',
       '''
       from math import exp, log

       def perplexity(ps):
           return exp(-sum(log(p) for p in ps) / len(ps))
       ''',
       hints=['Average the surprise first. Take the exponential at the end.'],
       starter='from math import exp, log\n\ndef perplexity(ps):\n    return sum(1 / p for p in ps) / len(ps)',
       check='assert abs(perplexity([1/512] * 7) - 512) < 1e-6\nassert perplexity([1.0, 1.0]) == 1.0\nassert abs(perplexity([0.5, 0.125]) - 4) < 1e-9',
       why='A perplexity of 19 means: on average the model was as unsure as if it had to choose among 19 equally likely tokens. The logarithm prevents the product of thousands of small numbers from becoming zero.'),
    CHECK('aitf-check', 'Check your understanding',
          Q('A layer finds nothing useful to add. What happens to the information from earlier layers?', [('It stays, because layers add to it', True), ('It is lost', False)], 'Residual connections carry the input past every block.'),
          Q('You double the width of a transformer. Its weights grow by about …', [('four times', True), ('two times', False)], 'Most tables have one side for the input width and one for the output width.'),
          Q('Why can the small model not read 200 tokens?', [('It has a learned row for only 128 positions', True), ('The page would be too slow', False)], 'With no row for position 129 there is nothing to add.'),
          Q('Training loss falls and loss on unseen text does not. What is the model doing?', [('Memorising', True), ('Generalising', False)], 'Use more text, a smaller model, or stop.')),
    H2('See it for real: open a published model', 'real'),
    P('SmolLM2 has 135 million weights and a free licence, and runs on any laptop. This script prints its tokens and its best guesses, the same things you saw in the lab.'),
    FILE('peek.py', '''
    # python3 -m pip install torch transformers
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    name = "HuggingFaceTB/SmolLM2-135M"
    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModelForCausalLM.from_pretrained(name)
    print(f"{sum(p.numel() for p in model.parameters()):,} weights in {model.config.num_hidden_layers} layers")

    ids = tok("The router sends the packet to the", return_tensors="pt")
    print([tok.decode(i) for i in ids.input_ids[0]])
    with torch.no_grad():
        scores = model(**ids).logits[0, -1]
    for p, i in zip(*scores.softmax(-1).topk(5)):
        print(f"{p:.1%} {tok.decode(i)!r}")
    '''),
    TEXT('''
    134,515,008 weights in 30 layers
    ['The', ' router', ' sends', ' the', ' packet', ' to', ' the']
    5.8% ' router'
    5.5% ' destination'
    4.5% ' server'
    4.2% ' other'
    2.7% ' client'
    '''),
    P('To build one from an empty file, follow Andrej Karpathy’s [nanoGPT](https://github.com/karpathy/nanoGPT) or the script that trained the model in this page, [train_bitgpt.py](https://github.com/JUPiTER-JVCK/CODEX_LMS/blob/main/tools/models/train_bitgpt.py), which is about 200 lines including the tokeniser.'),
    P('Read section 3.2 of Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762). Match the five steps of scaled dot-product attention to the calculation under [Attention: looking at the others](#ai-transformer/attention). The original translation model also has an encoder. The program and the invented head under [Attention: looking at the others](#ai-transformer/attention) follow a masked decoder head. The lab with “bank” uses no mask. [The Annotated Transformer](https://nlp.seas.harvard.edu/annotated-transformer/) puts implementation beside the equations.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The model you opened continues a text, and that is all it does. Next: [Training and Fine-Tuning](#ai-train) shows how such a model becomes an assistant that answers. After it, [Running Models](#ai-inference): what does it take to make this fast and cheap?'),
]

CHAPTER = chapter('ai-transformer', 'Inside a Transformer',
                  'Open a working language model in this page: tokens, attention, layers, and how it learned.', 'ai-foundations', 85,
                  ['Follow a token from text to numbers and back', 'Count the weights of a model', 'Write one attention head', 'Read a training curve and tell learning from memorising'],
                  blocks, [
                           ('attention head', 'one mechanism that lets each token collect content from earlier tokens'),
                           ('attention', 'a weighted mixture of values based on query and key comparisons'),
                           ('causal mask', 'the rule that a token cannot see later tokens'),
                           ('residual connection', 'adding a layer’s result to its input instead of replacing it'),
                           ('perplexity', 'the number of equally likely options that would leave a model equally unsure'),
                           ('rotary position embedding', 'encoding positions by turning queries and keys'),
                           ('mixture of experts', 'a layer in which a router activates only a few of many sub-networks'),
                           ('reasoning model', 'a model trained to write a long draft before it answers')],
                  part='ai', file='40b-011-transformer.gm',
                  needs=['ai-foundations', 'ml-neural', 'ml-linear'],
                  summary=[
                      'The small model in this page proposes a probability for each of its 512 tokens, draws one, and repeats. That loop is all that generating means.',
                      'Attention lets a token collect information from other tokens. A causal mask stops it peeking at later tokens during training.',
                      'Residual connections add each result to the row that came in. A learned position row tells the model where a token stands.',
                      'Loss is the average surprise. Perplexity is the number of equally likely tokens that would leave the model equally unsure.',
                      'Training and Fine-Tuning shows how such a model becomes an assistant that answers.',
                  ])
