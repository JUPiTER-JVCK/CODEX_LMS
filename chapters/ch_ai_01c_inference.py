from more import *

blocks = [
    P('[Training and Fine-Tuning](#ai-train) showed how a model becomes an assistant. Training happens once. Running happens a billion times. A model with eight billion weights sits on your disk. You ask it a question, and the first word takes two seconds. The rest streams out at twenty words a second. A colleague with a graphics card gets a hundred. A company serves ten thousand people from the same model at once. Where do these numbers come from? Almost all of them follow from one fact: to write one token, a dense model reads every weight once; a mixture-of-experts model reads only the experts chosen for that token.'),
    H2('Memory and speed: will it fit, and how fast can it go?', 'fit'),
    P('The size of the weights is a multiplication: number of weights times bits per weight. The speed limit is a division: memory bandwidth by that size. For one conversation, reading every weight once per token sets the speed unless a smaller model guesses ahead and the large model checks several tokens in one read.'),
    WIDGET('llmfit'),
    TABLE(['Set the lab to', 'And answer'], [
        ['8 billion, 16-bit, laptop with 16 GB', 'Why does it not fit, although 16 GB are installed?'],
        ['the same in 4 bits', 'By what factor did the speed limit rise, and why?'],
        ['70 billion on the 24 GB graphics card', 'Which is the smallest machine in the list that can hold it?'],
        ['8 billion, 128k tokens of context', 'What is now larger, the model or its notes?'],
        ['32 chats at once', 'Which part of the bar grows, and which does not?'],
    ]),
    H2('Prefill and decode: reading and writing are different work', 'phases'),
    P('A request has two phases. While **reading** the prompt, a phase called **prefill**, the model can process all its tokens side by side, which keeps a processor busy with arithmetic. While **writing**, called **decode**, it produces one token after another, and most of the time is spent waiting for memory. That gives two different numbers to watch: the time to the first token, which grows with the length of the prompt, and the tokens per second afterwards.'),
    RUN('''
    def answer_time(prompt, answer, read_speed, write_speed):
        first = prompt / read_speed
        return first, first + answer / write_speed

    cases = [("short question", 60, 200), ("a 20-page document, one-line answer", 12_000, 30), ("a long story", 100, 3_000)]
    for name, prompt, answer in cases:
        first, total = answer_time(prompt, answer, read_speed=600, write_speed=25)       # a laptop
        print(f"{name:38} first token after {first:5.1f} s, finished after {total:6.1f} s")
    '''),
    P('For the document almost all of the waiting is reading. A faster writer would not help. A shorter prompt would, or a prompt that has been read before.'),
    H2('KV cache and prompt caching: never read the same thing twice', 'cache'),
    P('While reading, the model computes a key and a value for every token in every layer. It keeps them, because every later token will want to look back. This store is the **key-value cache**, or KV cache. It is why the second token does not cost as much as the whole prompt, and it is also what fills up the memory of a server.'),
    LAB('kvcache', 'Make the sequences longer and see how few fit. Then switch from one large slab per chat to small blocks handed out on demand, the way an operating system hands out memory.'),
    P('Providers keep the cache of a prompt for a few minutes. If your next request begins with exactly the same tokens, that part is skipped and costs a fraction. “Exactly” is meant literally. A cache is valid from the start up to the first difference, and nothing after it counts.'),
    RUN('''
    def shared_prefix(a, b):
        n = 0
        while n < min(len(a), len(b)) and a[n] == b[n]:
            n += 1
        return n

    rules, handbook = ["rule"] * 800, ["page"] * 9000
    monday  = ["Today is Monday."] + rules + handbook + ["Question 1"]
    tuesday = ["Today is Tuesday."] + rules + handbook + ["Question 2"]
    print("date first:", shared_prefix(monday, tuesday), "tokens can be reused")

    monday  = rules + handbook + ["Today is Monday.", "Question 1"]
    tuesday = rules + handbook + ["Today is Tuesday.", "Question 2"]
    print("date last: ", shared_prefix(monday, tuesday), "tokens can be reused")

    full, write, read = 1.0, 1.25, 0.1            # relative prices per token: normal, stored, reused
    calls = 50
    print(f"50 calls without cache {calls * 9800 * full:9,.0f}   with cache {9800 * write + (calls - 1) * 9800 * read:9,.0f}")
    '''),
    P('Put what never changes first: rules, tool descriptions, documents. A tool description is the sentence that tells the model when to call a tool; [AI Agents](#ai-agents/tools) designs them. Put the date, the user’s name and the question last. Keep lists in a fixed order. This is the cheapest optimisation there is, and one timestamp at the top of a prompt undoes it. The price ratios in the example are typical. Look up those of your provider.'),
    H3('KV cache size: account for the first token and the thousandth', 'account-for-the-first-token-and-the-thousandth'),
    P('Each generated token adds its own keys and values, so the cache grows from the first token to the thousandth. Take a model with 32 layers, 8 heads that each store keys and values, and keys of width 128.'),
    RUN('''
    layers, heads, width = 32, 8, 128
    per_token = 2 * layers * heads * width * 2
    for length in (2048, 4096, 8192):
        print(length, per_token * length // 2**20, "MiB")
    ''', '2048 256 MiB\n4096 512 MiB\n8192 1024 MiB'),
    P('The first factor of two counts keys and values. The last counts bytes per stored number.'),
    WIDGET('aigguf'),
    P('In the lab above, set 7 billion weights, 4 bits and 4,096 tokens of context, and enter the memory your machine has free. The raw weights need 3.5 billion bytes, about 3.26 GiB, and this cache adds 0.50 GiB. Let two independent chats share the weights. Which of the two numbers doubles?'),
    H2('Quantisation: fewer bits', 'quantise'),
    P('Weights are trained with 16 bits. Rounded to 4 bits they take a quarter of the space and, by the rule from the beginning, can be read four times as fast. What does the rounding cost? Each small group of weights gets its own scale, and each weight is stored as one of sixteen steps on it.'),
    LAB('quantize', 'Go from 8 bits to 4 and then to 2, and watch the arrows from each weight to its nearest step grow. Then add the outlier: one large weight stretches the scale, and all the small ones collapse to zero.'),
    RUN('''
    import random
    random.seed(0)
    weights = [random.gauss(0, 0.05) for _ in range(4096)]
    weights[7] = 1.4                                       # one outlier

    def error(bits, group):
        total = 0
        for i in range(0, len(weights), group):
            part = weights[i:i + group]
            step = max(abs(w) for w in part) / (2 ** (bits - 1) - 1)
            total += sum((w - round(w / step) * step) ** 2 for w in part)
        return (total / sum(w * w for w in weights)) ** 0.5

    for bits in [8, 4, 3, 2]:
        print(f"{bits} bits: error {error(bits, 4096):6.1%} with one scale for all, {error(bits, 32):6.1%} with a scale for every 32")
    '''),
    P('With one scale per 32 weights the outlier harms only its neighbours. The price is the extra scales, which is why “4-bit” files take about 4.5 bits per weight. As a rule of thumb, 8 bits are hard to tell from the original, 4 bits are a good bargain, and below 3 bits a smaller model with more bits is usually the better choice. Test it on your own questions, and include rare names, numbers and long contexts. That is where rounding shows first.'),
    H3('Where precision goes'),
    P('One weight at a time shows both ways to lose. A tiny quantiser stores a signed integer and a scale. With a step of 0.25, the number 0.68 rounds to code 3. Reconstruct it as `3 × 0.25 = 0.75`. Large steps make small values indistinguishable. Small steps can force large values to the end of a limited range.'),
    RUN('''
    for step in (0.25, 0.1):
        for w in (0.03, 0.68, 1.6):
            code = max(-8, min(7, round(w / step)))
            print(step, w, code, round(code * step, 2))
    ''', '0.25 0.03 0 0.0\n0.25 0.68 3 0.75\n0.25 1.6 6 1.5\n0.1 0.03 0 0.0\n0.1 0.68 7 0.7\n0.1 1.6 7 0.7'),
    P('With the finer step, 0.68 is closer but 1.6 clips to 0.7. Real formats can also keep higher precision for selected tensors and pack the codes into bytes. Measure throughput and peak memory as well as quality.'),
    H2('GGUF: check an open-weight file', 'gguf'),
    P('GGUF packages model tensors and typed key-value metadata. Its header has a magic number, format version, tensor count and metadata count. The metadata can describe architecture and tokenisation. Tensor information records shape, type and offset. Validate lengths and offsets before you read arbitrary data. See [File Formats](#formats) for the same binary-reading habits.'),
    P('The multiplication under [Memory and speed: will it fit, and how fast can it go?](#ai-inference/fit), weights × bits ÷ 8, gives only the raw size. Block scales, tensor alignment, metadata and tensors that are not quantised add to it. While the model runs, leave space for the runtime and the key-value cache, which grows with context length, layer count and model layout. A model can fit on disk and still exceed the available RAM or VRAM.'),
    H2('Speculative decoding: guess ahead and check', 'speculative'),
    P('Reading is fast and writing is slow. So let a small, quick model write a guess for the next few tokens, and let the large one **read** the guess, all at once. Wherever it agrees, those tokens are finished. At the first disagreement its own token is used, and the guessing starts again from there.'),
    LAB('specdecode', 'Mark some guesses as wrong and count the tokens gained per pass. A bad guesser costs little. A good one doubles or triples the speed. The text is the same in both cases.'),
    EX('aiinf-ex-spec', 'Accept a draft', 'py',
       'Write `accept(draft, target)`. `draft` is the list of guessed tokens. `target` is what the large model would have chosen at each of these positions and at the one after, so it is one longer. Return the tokens that are kept: all guesses up to the first mismatch, followed by the large model’s own token at that position.',
       '''
       def accept(draft, target):
           kept = []
           for guess, right in zip(draft, target):
               kept.append(right)
               if guess != right:
                   return kept
           return kept + [target[len(draft)]]
       ''',
       hints=['Every pass yields at least one token, even if the first guess is wrong.', 'If all guesses are right, the large model’s extra token comes for free.'],
       starter='def accept(draft, target):\n    return draft',
       check='assert accept(["the","red","kite"], ["the","blue","kite","flies"]) == ["the","blue"]\nassert accept(["a","b"], ["a","b","c"]) == ["a","b","c"]\nassert accept(["x"], ["y","z"]) == ["y"]\nassert accept([], ["q"]) == ["q"]',
       why='The result is exactly what the large model would have written alone. A bad draft costs time and never quality. And even if every guess is wrong, one correct token comes out of each round.'),
    H2('Batching: serving many people', 'batching'),
    P('If reading the weights is the slow part, read them once and use them for many conversations at the same time. A server with 32 chats does 32 times the work for one trip through memory. Each chat becomes only a little slower. That is why a service can be cheaper than your own machine, and why a server that is busy is more efficient than one that is idle.'),
    P('Chats do not start and end together. With **continuous batching** a finished chat leaves the group and a waiting one takes its place after every token, instead of everybody waiting for the longest answer.'),
    RUN('''
    import random
    random.seed(3)
    jobs = [random.choice([20, 40, 60, 400]) for _ in range(64)]         # tokens to write
    seats = 8

    fixed = sum(max(jobs[i:i + seats]) for i in range(0, len(jobs), seats))     # a group waits for its slowest member
    waiting, running, steps = jobs[:], [], 0
    while waiting or running:
        while waiting and len(running) < seats:
            running.append(waiting.pop(0))
        running = [r - 1 for r in running if r > 1]
        steps += 1
    print(f"{sum(jobs)} tokens for {len(jobs)} chats, {seats} at a time")
    print(f"fixed groups      {fixed} steps, {sum(jobs) / (fixed * seats):.0%} of the seats used")
    print(f"continuous        {steps} steps, {sum(jobs) / (steps * seats):.0%} of the seats used")
    '''),
    H2('Hardware: the machine underneath', 'hardware'),
    P('Nearly all of the arithmetic is one operation: multiply a table by a table. Graphics processors do it with thousands of small units. Specialised chips lay out the units in a grid and let the numbers flow through, so that each value fetched from memory is used many times.'),
    LAB('systolic', 'Step the clock and follow one number on its way through the grid. Count how often it is used after having been loaded once.'),
    P('Read data sheets with this in mind. For running models, look at memory size first, memory bandwidth second, and the advertised number of operations third. For training and for long prompts the order is reversed.'),
    H2('Practice', 'practice'),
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
    CHECK('aiinf-check', 'Check your understanding',
          Q('A machine moves 100 GB per second and the model is 5 GB. How many tokens per second can one chat reach at most, without speculative decoding?', [('20', True), ('100', False), ('500', False)], 'Without speculative decoding, every token needs all 5 GB: 100 / 5 = 20.'),
          Q('Your prompt starts with the current time in seconds. What does the prompt cache save?', [('Nothing', True), ('Everything after the time', False)], 'The first difference ends the shared prefix.'),
          Q('Why does speculative decoding not change the text?', [('The large model checks every token and overrules wrong guesses', True), ('The small model is just as good', False)], 'Only tokens the large model would have chosen are kept.'),
          Q('Which grows with the number of simultaneous chats?', [('The key-value cache', True), ('The weights', False)], 'The weights are shared. Each chat needs its own notes.'),
          Q('What does GGUF contain?', [('Metadata and tensors', True), ('A complete training corpus', False)], 'The weights and metadata support inference.'),
          Q('Why can runtime memory exceed the weight file size?', [('The runtime and KV cache need memory', True), ('File size equals peak RAM', False)], 'The KV cache grows with the context.')),
    PROJECT('aiinf-project', 'Measure your own machine', 'basics', 45, ['measurement', 'local models', 'estimation'],
            H3('Predict'), P('Look up the memory bandwidth of your Mac (System Information names the chip, Apple’s specification page the bandwidth). In the memory lab under the cache calculation, set 4 billion weights and 4 bits, and divide your bandwidth by the size of the weights to predict the speed limit: 1.86 GiB is 2 billion bytes, so 100 GB/s allows 50 tokens per second.'),
            H3('Measure'), P('Run the model with the command below, once with a short prompt and once with a page of text pasted in. Note the prompt evaluation rate and the evaluation rate.'),
            H3('Explain'), P('Compute measured speed divided by limit. Between 50% and 90% is normal. Repeat with the model in 8 bits, and check whether the speed changes by the ratio of the file sizes.')),
    PROJECT('ai-foundations-project', 'Choose a model for a local budget', 'core', 45, ['tokenisation', 'quantisation', 'licences'],
            H3('Set a limit'), P('Choose a machine’s RAM and VRAM limits, a context target and an output reserve. Calculate input capacity.'),
            H3('Compare formats'), P('Compare two quantisation choices, estimate weights and KV cache, then inspect the actual file sizes and licences.'),
            H3('Record a measurement'), P('Run a short local prompt on a model already installed. Compare peak memory and answer length with the estimate.')),
    H2('See it for real: Ollama on your Mac', 'real'),
    SH('''
    brew install ollama
    ollama serve &                       # or start the app
    ollama run --verbose qwen3:4b "Explain what a subnet mask does in two sentences."
    ollama ps                            # loaded models, their size, and whether they run on the GPU
    ollama list                          # the models already on your disk
    llama-cli --help                     # optional: only if you have installed llama.cpp
    '''),
    P('`--verbose` prints two rates at the end: “prompt eval rate” for reading and “eval rate” for writing. Model names change every few months. The [library](https://ollama.com/library) lists what is available, and the tags of each model name the number of weights and bits. For a server with many users look at vLLM, whose authors describe the paged cache in [their paper](https://arxiv.org/abs/2309.06180).'),
    P('Ollama, llama.cpp and LM Studio all run models on your own machine. Model families use different prompt templates and terms. The [GGUF layout](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md) shows where a file keeps its counts and tensor descriptors.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The language models so far wrote one token after another. Pictures are made in another way. Next: [Images from Noise: Diffusion and Vision](#ai-images) starts with nothing but noise and removes it step by step. After it, [AI APIs](#ai-apis) talks to models that run on somebody else’s machine.'),
]

CHAPTER = chapter('ai-inference', 'Running Models: Memory, Speed and Cost',
                  'Predict whether a model fits and how fast it can be, then measure it on your own machine.', 'ai-train', 80,
                  ['Estimate memory and speed from two numbers', 'Order a prompt so that it can be cached', 'Explain quantisation and speculative decoding', 'Measure reading and writing speed', 'Read and size a GGUF file'],
                  blocks, [('time to first token', 'elapsed time until a request produces its first output token; for the model itself, how long it reads before it starts to write'),
                           ('prefill and decode', 'the two phases of a request: reading the whole prompt side by side, then writing token after token'),
                           ('key-value cache', 'the stored keys and values of all tokens read so far'),
                           ('prompt caching', 'reusing the work done for an identical beginning of a prompt'),
                           ('quantisation (models)', 'storing weights in fewer bits with a scale per small group'),
                           ('GGUF', 'a binary container with model metadata and tensor descriptions and data'),
                           ('speculative decoding', 'letting a small model guess and a large one check several tokens at once'),
                           ('continuous batching', 'filling a free place in a running group after every token'),
                           ('memory bandwidth', 'how many bytes per second can be read from memory')],
                  part='ai', file='40b-012-inference.gm',
                  needs=['ai-transformer', 'machine', 'os-internals'],
                  summary=[
                      'The size of the weights is the number of weights times the bits per weight. The speed limit is memory bandwidth divided by that size, unless a smaller model guesses ahead and the large model checks.',
                      'Prefill reads the prompt side by side. Decode writes one token after another. The key-value cache stores keys and values so later tokens need not recompute them.',
                      'Prompt caching reuses an identical beginning of a prompt. Quantisation stores weights in fewer bits with a scale per small group.',
                      'Continuous batching fills a free place in a running group after every token. GGUF holds metadata and tensors.',
                      'Images from Noise makes pictures by starting from noise and removing it step by step.',
                  ])
