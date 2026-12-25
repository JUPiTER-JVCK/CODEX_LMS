from buildkit import *

blocks = [
    P('Draw a digit with your finger, and a page says what it is. No server is asked, no company is involved. The page contains fifty thousand numbers that you have trained yourself, and thirty lines of JavaScript that calculate with them. This project takes a model all the way from the data to somebody’s phone. That way has more stations than most tutorials admit, and the most interesting mistakes are hidden between them.'),
    WIDGET('digits'),
    P('This is a relative of what you are going to build. It uses a slightly different network, from the chapter [Neural Networks from Scratch](#ml-neural).'),
    TABLE(['You need', 'Details'], [
        ['Time', 'two evenings, one minute of which is training'],
        ['Chapters', '[Neural Networks from Scratch](#ml-neural), [The DOM](#dom); helpful: [Linear Models from Scratch](#ml-linear)'],
        ['Tools', '`python3 -m pip install scikit-learn`, a browser, Node.js for the tests'],
        ['You practise', 'training, making data harder, moving a model between languages, preparing input'],
    ]),
    KIT('digits', 'Everything, including the trained numbers. You can open the page at once and train later.', 'Digit reader'),
    H2('Train', 'train'),
    P('The collection **MNIST** contains 70,000 handwritten digits as small grey pictures of 28 by 28 pixels. American census workers and school pupils wrote them in the 1990s. Ten thousand of them are locked away for the final examination. The rest is for learning. The network has 784 inputs, 64 neurons in the middle and ten outputs.'),
    P('That alone gives 97.4% within ten seconds, and one could be satisfied. But then a real person draws, a little crooked, a little too far to the left. Let us simulate that and examine the network with pictures that have been shifted, slanted and made bolder at random.'),
    TABLE(['Trained with', 'Clean examination', 'Disturbed examination'], [
        ['the original pictures', '97.4%', '**72.0%**'],
        ['pictures disturbed anew in every round', '97.6%', '**95.7%**'],
    ]),
    P('The clean examination hardly notices a difference. The other one is a disaster. The first network had learned what digits look like **in the middle of the picture, upright, with a medium pen**. Nobody told it that the rest is unimportant. So show it: disturb every picture in each round in a different way. That is called **augmentation**. It costs a few lines and is often worth more than ten times as much data.'),
    SRC('digits', 'train.py', 'def disturb', '    return out.astype'),
    TERM('''
    $ python3 train.py
    round  1: 93.62% right, 87.06% of the disturbed ones, 3 s
    round  5: 96.70% right, 93.77% of the disturbed ones, 16 s
    round 10: 97.13% right, 94.89% of the disturbed ones, 32 s
    round 15: 97.57% right, 95.68% of the disturbed ones, 48 s
    243 of 10,000 wrong, for example number 115, 151, 158, 241, 247
    '''),
    P('Look at some of the wrong ones. With several you would hesitate too.'),
    H2('Quantisation: one byte per number', 'pack'),
    P('50,890 numbers with four bytes each are 200 KB. That is not much, but a page should load quickly. Do you need all the digits after the point? Divide by the largest value, multiply by 127, round. One byte per number remains, and a single scale to get back. This is the simplest form of **quantisation**, the same trick with which [large language models](#ai-inference) fit into a laptop.'),
    RUN('''
    import random
    random.seed(1)
    weights = [random.gauss(0, 0.2) for _ in range(784)]
    pixels = [random.random() if random.random() < 0.2 else 0 for _ in range(784)]

    scale = max(map(abs, weights)) / 127
    small = [round(w / scale) for w in weights]                     # whole numbers from -127 to 127
    back = [q * scale for q in small]

    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    print("first weights: ", [round(w, 4) for w in weights[:5]])
    print("as bytes:      ", small[:5])
    print("and back:      ", [round(w, 4) for w in back[:5]])
    print(f"sum in a neuron: {dot(weights, pixels):.4f} exact, {dot(back, pixels):.4f} from bytes")
    '''),
    H2('Calculate in the page', 'forward'),
    P('A network of this kind is two rounds of “multiply and add”, with a simple rule in between: negative becomes zero. For that nobody needs a library.'),
    SRC('digits', 'reader.js', '// 784 numbers go in', '  return powers.map'),
    P('Does JavaScript calculate the same as Python? Do not look at it, test it. The training program stores sixty pictures together with **its** answers, the wrong ones included. The page must give exactly the same answers. Whoever compares only with the right digits overlooks a transposed matrix that is still right in 90% of the cases.'),
    SRC('digits', 'reader.test.js', 'test("the page says the same', '});'),
    EX('prdigits-ex-forward', 'One layer', 'js',
       'Write `layer(weights, bias, values)`. `weights` is a list of rows, one per neuron. Return for each neuron the sum of weight times value over the whole row, plus its bias, and 0 if the result is negative. Then write `softmax(values)`, which turns any numbers into probabilities. Subtract the largest value first, so that `Math.exp` does not overflow.',
       '''
       function layer(weights, bias, values) {
         return weights.map((row, n) => Math.max(0, row.reduce((sum, w, i) => sum + w * values[i], bias[n])));
       }

       function softmax(values) {
         const top = Math.max(...values), powers = values.map((v) => Math.exp(v - top));
         const total = powers.reduce((a, b) => a + b);
         return powers.map((p) => p / total);
       }
       ''',
       hints=['`reduce` can start with the bias.', '`Math.exp(1000)` is Infinity, and Infinity divided by Infinity is not a number.'],
       starter='function layer(weights, bias, values) {\n  return weights.map((row) => row.reduce((sum, w, i) => sum + w * values[i], 0));\n}\n\nfunction softmax(values) {\n  const powers = values.map((v) => Math.exp(v));\n  const total = powers.reduce((a, b) => a + b);\n  return powers.map((p) => p / total);\n}',
       check='const r = layer([[1, 2], [-1, 0], [0.5, 0.5]], [1, 0, -1], [3, 4]);\nassert(JSON.stringify(r) === "[12,0,2.5]", JSON.stringify(r));\nconst s = softmax([1, 1, 1, 1]);\nassert(s.every((p) => Math.abs(p - 0.25) < 1e-12));\nconst big = softmax([1000, 999]);\nassert(Math.abs(big[0] - 0.7310585786) < 1e-6, "large numbers must not overflow: " + big);',
       why='That is the whole network: one of these layers, then a last layer with no zeroing, then softmax. Everything it knows is in the numbers. With 64 neurons that is about 50,000 multiplications, and your browser needs less than a millisecond for them.'),
    H2('Preparing the input: the most important forty lines', 'normalise'),
    P('Now everything is right, and still the page reads miserably at first. The reason is not in the network. The pictures in MNIST were **prepared**: every digit was scaled to 20 pixels and placed so that its centre of gravity is in the middle. Your finger does not do that. If you do not treat the drawing in the same way, you show the network something it has never seen.'),
    SRC('digits', 'reader.js', 'export function normalise', '    out[r * SIZE + c]', 'reader.js (part)'),
    P('This is true far beyond digits: **the input in use must go through exactly the same preparation as the input in training**. When a model is excellent in the test and disappoints in practice, look here first. That is why the finished page shows a small picture labelled “what the network sees”. It is worth more than any debugger.'),
    H2('Build it', 'build'),
    PROJECT('prdigits-project', 'From the data to the phone', 'intermediate', 180, ['scikit-learn', 'neural networks', 'JavaScript', 'canvas'],
            H3('Train plainly'), P('Load MNIST, train without disturbance, note the result.'),
            H3('Examine properly'), P('Write `disturb` and examine with it. Be shocked. Then train with it.'),
            H3('Take it across'), P('Write the numbers into a JSON file, calculate in JavaScript, compare the sixty answers.'),
            H3('A sheet to draw on'), P('A canvas with `pointerdown` and `pointermove`. Show the small picture right away, before you connect the network.'),
            H3('Prepare'), P('Write `normalise`. Test: large, small, in a corner, it must always be the same picture.'),
            H3('Let others draw'), P('Ask five people for ten digits each. Note every mistake together with the small picture. Which digits are confused? Is it the network or the preparation?'),
            H3('Say “I do not know”'), P('Draw a letter. The network will claim with great certainty that it is a digit, because it has never learned anything else. From which probability on should the page admit doubt?')),
    H2('Make it yours', 'yours'),
    UL('**Your own signs**: collect a hundred examples of five symbols with the page itself (a button “save” that adds pictures to a file), and train with them.',
       '**A calculator** that reads `3+4=` and writes the result.',
       '**Smaller**: with how few neurons does it still reach 95%? How large is the page then?',
       '**A better eye**: the lab above uses convolutions. With only 6,000 weights it reaches 98.9%. Why does it need so few?'),
    H2('Practice', 'practice'),
    CHECK('prdigits-check', 'Check your understanding',
          Q('The network is right in 97% of the test pictures and hopeless with your drawings. What do you check first?', [('Whether your drawings are prepared like the training pictures', True), ('Whether more neurons help', False)], 'Look at the small picture.'),
          Q('Why are the answers of the page compared with those of the Python version and not with the right digits?', [('Because every difference shows a mistake in the transfer', True), ('Because the right digits are unknown', False)], 'The wrong answers must match as well.'),
          Q('What does augmentation tell the network?', [('Which differences are unimportant', True), ('Which digits are frequent', False)], 'A shifted seven is still a seven.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Yann LeCun, Corinna Cortes and Christopher Burges published MNIST in 1998. The [documentation of scikit-learn](https://scikit-learn.org/stable/modules/neural_networks_supervised.html) describes the training program used here. If you want to put larger models into a page, look at [ONNX Runtime Web](https://onnxruntime.ai/docs/tutorials/web/) or [Transformers.js](https://huggingface.co/docs/transformers.js/index). Next project: [An Assistant on a Leash](#pr-agent).'),
]

CHAPTER = chapter('pr-digits', 'B07: Teach a Page to Read Digits',
                  'Train a small network, pack it into one byte per number, and let it read what a finger draws.', 'pr-kv', 180,
                  ['Train a network and examine it honestly', 'Make training data harder on purpose', 'Carry a model from Python to JavaScript', 'Prepare the input exactly as in training'],
                  blocks, [('MNIST', 'a classic collection of 70,000 handwritten digits'),
                           ('augmentation', 'changing training examples at random in ways that do not change the answer'),
                           ('training–serving skew', 'a difference between how data are prepared in training and in use')],
                  part='proj', file='43p-1-07-digits.gm', section=SECTION,
                  needs=['ml-neural', 'dom'],
                  summary=[
                      'MNIST is 70,000 handwritten digits. A network trained on the original pictures scores 97.4% on the clean examination and 72.0% when the pictures are shifted, slanted and made bolder.',
                      'Augmentation disturbs every picture in each round in a different way, so the network learns which differences do not change the digit.',
                      'Quantisation stores one byte per number, with a single scale to get the values back.',
                      'The page must give the same answers as the training program, including the wrong ones. Otherwise a mistake in the transfer stays hidden.',
                      'The input in use must go through exactly the same preparation as the input in training. The small picture labelled what the network sees shows whether it did.',
                  ])
