from more import *

blocks = [
    P('[Computer Vision with OpenCV](#opencv) slid a kernel whose numbers you chose by hand. [Linear Models from Scratch](#ml-linear) ended at a wall: a weighted sum can only draw a straight line. The way through the wall is almost insultingly simple. Feed the outputs of several such sums into another one, with a bend in between. This chapter builds that, trains it by hand, watches it learn, and ends with a network that reads your handwriting in this page.'),
    H2('Hidden layers: watch a network learn', 'watch'),
    P('Before any theory, press **Train**. Two inputs go in on the left. Three neurons each draw one soft line. The last neuron combines them. After a few hundred passes the three lines have closed round the inner group.'),
    WIDGET('nnplay', title='Three neurons draw a triangle', data='ring', layers=1, neurons=3, act='tanh', rate=0.3),
    TABLE(['Try this', 'And explain'], [
        ['Ring with 2 neurons instead of 3', 'Why can two lines not close a shape?'],
        ['Ring with activation “none”', 'Why does it fail, however many neurons and layers you give it?'],
        ['Corners with 2 neurons, several fresh starts', 'Why does it sometimes get stuck, depending on where it began?'],
        ['Spiral with 1 layer of 8, then 2 layers of 8', 'Which one learns the arms, and how many weights does each have?'],
        ['Ring with learning rate 3', 'What does the loss curve do?'],
    ]),
    P('The second row is the key to everything. A sum of sums is just another sum. Without the bend, a network of a hundred layers is exactly as clever as one neuron. The bend is called the **activation function**. A popular one, the rectified linear unit or ReLU, is nothing but “replace negative numbers by zero”.'),
    H2('Hidden layers: what a hidden layer adds to a straight line', 'hidden-layers'),
    P('A small machine operates safely between two and eight degrees. A sensor value below two should trigger an alert. A value above eight should also trigger one. A technician plots readings of zero, five and ten on a line. The desired answers are alert, quiet, alert. Can a single weighted sum followed by one threshold draw that pattern?'),
    P('If the weight is positive the score rises with temperature. Once the score passes the threshold it stays above it. A negative weight reverses the direction. A zero weight ignores temperature entirely. None can switch on at both ends and off in the middle. Training longer cannot give a straight line another bend.'),
    P('Build two small detectors instead. One reports how far the reading falls below two, with a floor of zero. The other reports how far it rises above eight, also with a floor of zero. Each applies a linear expression followed by ReLU. Add the results and inspect the score.'),
    RUN('''
    def relu(x):
        return max(0, x)

    for t in [0, 2, 5, 8, 10]:
        cold = relu(2 - t)
        hot = relu(t - 8)
        print(t, cold, hot, cold + hot)
    ''', '0 2 0 2\n2 0 0 0\n5 0 0 0\n8 0 0 0\n10 0 2 2'),
    P('The two intermediate values form a tiny hidden layer. The output is positive precisely outside the safe interval. Remove the two ReLU operations on paper. Adding `2 - t` to `t - 8` gives minus six for every input. That is the sum of sums again: without the bend the temperature cancels out of the score, and no further straight-line step can bring it back.'),
    P('Here we supplied the weights and offsets because the operating limits were already known. A direct rule would be easy to maintain for this machine. Learning becomes useful when examples reveal complicated boundaries that we cannot state in advance. Even then, whether a network can express a useful rule and whether its training data actually teach that rule are separate questions.'),
    H3('Wire a network that can separate opposites'),
    P('Two door sensors should agree. Raise an alarm when exactly one is active. Plot the four possible inputs as corners of a square. The two alarms occupy opposite corners. Try drawing a single straight line with both alarms on one side and both quiet points on the other.'),
    ASCII('''
    second
      1    alarm     quiet
      0    quiet     alarm
           0         1      first
    '''),
    P('One linear threshold cannot do this. Build two hidden features instead. The first asks whether the first input exceeds the second. The other asks the reverse. ReLU, `max(0, x)`, keeps only the positive evidence of each.'),
    STEP('Two hidden units implement exclusive OR',
         '''
         for a in [0, 1]:
             for b in [0, 1]:
                 left = max(0, a - b)
                 right = max(0, b - a)
                 alarm = left + right
                 print(a, b, alarm)
         ''',
         '''
         for (const a of [0, 1]) {
             for (const b of [0, 1]) {
                 const left = Math.max(0, a - b);
                 const right = Math.max(0, b - a);
                 const alarm = left + right;
                 console.log(a, b, alarm);
             }
         }
         ''',
         {3: 'The first unit uses weights +1 and −1.',
          4: 'The second flips those weights.',
          5: 'The output uses weights +1 and +1 on the two hidden values.',
          'end': 'For both matching pairs the two hidden units are silent.'}),
    P('Without the two max operations, adding the differences always gives zero. We chose the weights by hand. A training algorithm would start with different weights and use labelled examples to reduce a loss.'),
    H2('Backpropagation: who is to blame?', 'backprop'),
    P('The network gave a wrong answer. It has thousands of weights. Which ones should change, and in which direction? You could nudge each weight a little and see whether the loss falls, but that needs one full calculation per weight. **Backpropagation** finds the answer for all weights in a single backward pass, by passing the blame from the output to the input.'),
    LAB('backprop', 'Follow one training example forwards, then follow the blame backwards. Press train and watch the loss.'),
    P('The rule is the chain rule from school. If turning weight w up by a little raises z by 3 times as much, and raising z raises the loss by 2 times as much, then turning w up raises the loss by 6 times as much. Every node needs to know only its own small piece. Here is an engine that does this for any calculation, in thirty lines.'),
    RUN('''
    class Value:
        """A number that remembers how it was made."""
        def __init__(self, data, parents=(), backward=lambda g: ()):
            self.data, self.parents, self.pass_back, self.grad = data, parents, backward, 0.0
        def __add__(self, o):
            o = o if isinstance(o, Value) else Value(o)
            return Value(self.data + o.data, (self, o), lambda g: (g, g))
        def __mul__(self, o):
            o = o if isinstance(o, Value) else Value(o)
            return Value(self.data * o.data, (self, o), lambda g: (g * o.data, g * self.data))
        def relu(self):
            return Value(max(0.0, self.data), (self,), lambda g: (g if self.data > 0 else 0.0,))
        def backward(self):
            order, seen = [], set()
            def visit(v):
                if v not in seen:
                    seen.add(v)
                    for p in v.parents:
                        visit(p)
                    order.append(v)
            visit(self)
            self.grad = 1.0
            for v in reversed(order):
                for p, g in zip(v.parents, v.pass_back(v.grad)):
                    p.grad += g

    w, x, b = Value(0.5), Value(3.0), Value(-1.0)
    y = (w * x + b).relu()                    # 0.5
    error = y + -2.0                          # we wanted 2
    loss = error * error
    loss.backward()
    print("loss", loss.data, " blame: w", w.grad, " b", b.grad)

    nudge = 0.001                             # check by trying it out
    print("measured slope of w", round((((0.5 + nudge) * 3 - 1 - 2) ** 2 - loss.data) / nudge, 2))
    '''),
    P('PyTorch and JAX do this for tables of numbers instead of single ones, and on a graphics card. The idea is the same: write the forward calculation, and get the backward one for free. The last two lines are a habit worth copying. When you write your own gradient, check it by nudging.'),
    H2('Training from scratch: a network from nothing', 'scratch'),
    P('Eight hidden neurons, two inputs, one output, and a problem no line can solve: is a point inside a circle? The code below is complete. Read the two marked lines, which are the whole of backpropagation for this network. The slope of **tanh** at a hidden value `h` is `1 - h²`: near zero the bend is steep, and far out it flattens, so a saturated neuron passes little blame backwards.'),
    RUN('''
    import random
    from math import exp, tanh
    random.seed(7)
    data = [((x, y), 1 if x*x + y*y < 0.4 else 0) for x, y in ((random.uniform(-1, 1), random.uniform(-1, 1)) for _ in range(400))]
    train, test = data[:300], data[300:]
    H = 8
    W = [[random.gauss(0, 1) for _ in range(3)] for _ in range(H)]        # two weights and an offset per hidden neuron
    V = [random.gauss(0, 1) for _ in range(H + 1)]

    def forward(p):
        h = [tanh(w[0] * p[0] + w[1] * p[1] + w[2]) for w in W]
        return h, 1 / (1 + exp(-(sum(v * a for v, a in zip(V, h)) + V[H])))

    for epoch in range(61):
        random.shuffle(train)
        rate = 0.2 / (1 + epoch / 10)                                       # large steps first, small ones later
        for p, y in train:
            h, out = forward(p)
            blame = out - y                                                 # at the output
            hidden = [blame * V[i] * (1 - h[i] ** 2) for i in range(H)]     # passed back through each neuron
            for i in range(H):
                V[i] -= rate * blame * h[i]
                for j, value in enumerate((p[0], p[1], 1)):
                    W[i][j] -= rate * hidden[i] * value
            V[H] -= rate * blame
        if epoch % 20 == 0:
            right = sum((forward(p)[1] > 0.5) == y for p, y in test)
            print(f"after {epoch + 1:2} passes: {right} of {len(test)} unseen points right")
    '''),
    P('This seed prints 96 right after 41 passes and 94 after 61. With 100 test points, a drop of two is the noise of that small set, not a collapse of the training.'),
    H2('Convolution: look at small patches', 'conv'),
    P('This is the kernel from [Kernels and edges](#opencv/kernel). The sliding step is the same. Only the numbers in the filter are learned from examples, instead of chosen by hand. A photo of 1,000 by 1,000 pixels has a million inputs. A neuron connected to all of them has a million weights, and it would have to learn what an edge looks like separately at every position. **Convolution** shares: one small filter, say 5 by 5, slides over the whole picture and reports where it found its pattern. Twenty-five weights, used almost a million times.'),
    P('A second layer slides over the reports of the first and finds combinations: a corner is two edges, a loop is several bends. Below is such a network with 5,994 weights. It was trained on 60,000 digits written by American pupils and census workers. Draw your own.'),
    WIDGET('digits'),
    P('Now try to break it. Draw a 7 with and without a bar. Draw a digit in the corner, very small, or lying on its side. Draw a letter. It will answer with confidence, because all it can say is one of ten digits. “None of these” was never among the options. Remember this whenever a system reports 99%.'),
    CALLOUT('note', 'Why your drawing is moved before it is read', 'The training pictures were centred and scaled to the same size. The lab does the same to yours, otherwise the network would fail on things it has never seen. A model is only as good as the match between its training data and its use.'),
    H2('Training tricks: making training work', 'practice-tricks'),
    TABLE(['Name', 'What it does', 'Why'], [
        ['Mini-batches', 'compute the gradient on 32 or 256 examples at a time', 'nearly as good a direction, thousands of times cheaper'],
        ['Adam', 'gives every weight its own step size from its recent gradients', 'less tuning of the learning rate'],
        ['Warm-up and decay', 'start with small steps, speed up, slow down towards the end', 'large steps too early can ruin a fresh network'],
        ['Normalisation', 'keeps the numbers inside the network at a similar size', 'deep networks do not explode or fade'],
        ['Residual connections', 'each layer adds a correction to its input', 'the gradient has a direct way back through a hundred layers'],
        ['Dropout', 'switches off random neurons during training', 'no neuron can rely on one particular other'],
        ['More varied data', 'shifts, turns and distorts the examples', 'usually helps more than anything else in this table'],
        ['Early stopping', 'keeps the version that did best on held-out data', 'later versions memorise'],
    ]),
    P('How much do varied data help? We trained the digit reader above twice, for six passes each. Trained on the original pictures it got 98.5% of the test digits right, and 88% once those were shifted, turned and thickened. Trained on changed copies it got 98.6% and 96%. The official test set would have shown no difference at all.'),
    H2('Practice', 'practice'),
    EX('mlnn-ex-conv', 'Slide a filter', 'py',
       'Write `convolve(image, kernel)`. Both are lists of rows. Place the kernel at every position where it fits completely, multiply it with the pixels underneath, and add up. Return the table of results. A 5×5 image and a 3×3 kernel give a 3×3 result.',
       '''
       def convolve(image, kernel):
           kh, kw = len(kernel), len(kernel[0])
           return [[sum(kernel[i][j] * image[r + i][c + j] for i in range(kh) for j in range(kw))
                    for c in range(len(image[0]) - kw + 1)]
                   for r in range(len(image) - kh + 1)]
       ''',
       hints=['How many positions fit? Height of the image minus height of the kernel, plus one.', 'Four loops: two for the position, two inside the kernel.'],
       starter='def convolve(image, kernel):\n    return image',
       check='''
       edge = [[-1, 1]]
       assert convolve([[0, 0, 9, 9]], edge) == [[0, 9, 0]]
       img = [[1,2,3],[4,5,6],[7,8,9]]
       assert convolve(img, [[1,0],[0,1]]) == [[6,8],[12,14]]
       assert convolve(img, [[1]]) == img
       assert convolve(img, [[1]*3]*3) == [[45]]
       ''',
       why='The same nine weights are used everywhere. That is why the filter finds an edge wherever it is, and why a layer needs so few weights. Libraries call this convolution, although strictly speaking the kernel would have to be flipped.'),
    EX('mlnn-ex-count', 'How many weights?', 'py',
       'Write `count(layers)`, which returns the number of weights, offsets included. Each layer is a tuple: `("dense", inputs, outputs)` or `("conv", size, channels_in, channels_out)`, where size is the side of a square filter. Every output neuron or output channel has one offset. An output channel here is one learned filter’s report: eight output channels means eight filters, each producing its own picture of where it found its pattern. OpenCV already used colour channels; a filter’s output channel is that new report.',
       '''
       def count(layers):
           total = 0
           for kind, *n in layers:
               if kind == "dense":
                   total += (n[0] + 1) * n[1]
               else:
                   total += (n[0] * n[0] * n[1] + 1) * n[2]
           return total
       ''',
       hints=['A dense neuron has one weight per input plus one offset.', 'A filter of size 5 over 8 channels has 5·5·8 weights plus one offset.'],
       starter='def count(layers):\n    return 0',
       check='assert count([("dense", 2, 3), ("dense", 3, 1)]) == 13\nassert count([("conv", 5, 1, 8), ("conv", 5, 8, 16), ("dense", 256, 10)]) == 5994, "the digit reader in this chapter has 5994"\nassert count([]) == 0',
       why='A dense layer from a small picture of 100 × 100 pixels to 100 neurons has a million weights. A 3 × 3 filter bank with 32 outputs has 320 for a grey picture of any size. That is the whole reason for convolutions.'),
    CHECK('mlnn-check', 'Check your understanding',
          Q('What does a network of ten layers without activation functions compute?', [('The same kind of function as a single layer', True), ('Something ten times more powerful', False)], 'Sums of sums are sums.'),
          Q('Why is backpropagation so much cheaper than nudging every weight?', [('One backward pass gives the slope for all weights', True), ('It skips the small weights', False)], 'Nudging needs one forward calculation per weight.'),
          Q('Why does a convolution need so few weights?', [('The same filter is used at every position', True), ('It looks at only one pixel', False)], 'Sharing weights also means that a pattern learned in one corner is recognised in another.'),
          Q('The digit reader says “8, 97%” for the letter B. What does this show?', [('It must choose among ten digits and cannot say “none”', True), ('B looks exactly like 8', False)], 'Its confidence compares the options it has. It says nothing about inputs of another kind.')),
    PROJECT('mlnn-project', 'Attack the digit reader', 'intermediate', 50, ['evaluation', 'robustness', 'reporting'],
            H3('Collect your own test set'), P('Draw each digit three times in the lab and write down what it says and how sure it is. Thirty drawings, one table.'),
            H3('Find its weakness'), P('Change one thing at a time: thickness, slant, size, a small stray dot. Which change costs the most accuracy? Keep a screenshot of the most confident wrong answer.'),
            H3('Write three sentences for a customer'), P('State the accuracy on the official test set, the accuracy on your drawings with an interval (see [Statistics](#stats)), and the conditions under which it should not be used.')),
    H2('See it for real: the same network in PyTorch', 'real'),
    P('This is the network of the lab. Seventeen lines of code, and most of them describe the data. Three passes take well under a minute on a laptop.'),
    FILE('digits.py', '''
    # python3 -m pip install torch torchvision
    import torch
    from torch import nn
    from torchvision import datasets, transforms

    to_tensor = transforms.ToTensor()
    train = torch.utils.data.DataLoader(datasets.MNIST("data", train=True, download=True, transform=to_tensor), batch_size=128, shuffle=True)
    test = torch.utils.data.DataLoader(datasets.MNIST("data", train=False, transform=to_tensor), batch_size=1000)

    net = nn.Sequential(nn.Conv2d(1, 8, 5, stride=2), nn.ReLU(), nn.Conv2d(8, 16, 5, stride=2), nn.ReLU(), nn.Flatten(), nn.Linear(256, 10))
    optimiser = torch.optim.AdamW(net.parameters(), lr=2e-3)
    for epoch in range(3):
        for pictures, labels in train:
            loss = nn.functional.cross_entropy(net(pictures), labels)
            optimiser.zero_grad()
            loss.backward()
            optimiser.step()
        with torch.no_grad():
            right = sum((net(p).argmax(1) == y).sum().item() for p, y in test)
        print(f"epoch {epoch + 1}: {right / 100:.1f}% of 10,000 test digits")
    '''),
    TEXT('''
    epoch 1: 95.2% of 10,000 test digits
    epoch 2: 96.8% of 10,000 test digits
    epoch 3: 97.1% of 10,000 test digits
    '''),
    P('`loss.backward()` is the `Value.backward()` from above. Everything else you have now built yourself once. To go further, read [Neural Networks and Deep Learning](https://neuralnetworksanddeeplearning.com/), a free book that spends its whole length on this one data set.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Your network looks at one picture of a fixed size and names it. A sentence has no fixed size, and the meaning of a word depends on the others. Next: [AI Foundations: Models, Tokens and Weights](#ai-foundations) turns to networks that read text. [Inside a Transformer](#ai-transformer/contextual-meaning) shows how a word takes its meaning from the others.'),
]

CHAPTER = chapter('ml-neural', 'Neural Networks from Scratch',
                  'Train a network live, write backpropagation yourself, and draw digits for one that runs in this page.', 'opencv', 75,
                  ['Explain what a hidden layer and an activation add', 'Write a tiny automatic differentiation engine', 'Train a network in plain Python', 'Say what convolution shares and why it matters'],
                  blocks, [('activation function', 'the bend between layers without which depth is useless'),
                           ('ReLU', 'an activation returning the larger of zero and its input'),
                           ('backpropagation', 'computing the slope of the loss for all weights in one backward pass'),
                           ('epoch (training)', 'one pass over the training data'),
                           ('mini-batch', 'the small group of examples used for one step'),
                           ('convolution', 'sliding one small filter over a whole picture'),
                           ('feature map', 'the picture of where a filter found its pattern'),
                           ('data augmentation', 'training on shifted, turned or otherwise changed copies')],
                  part='data', file='28.064-neural.gm',
                  needs=['ml-linear', 'opencv', 'py-oop'],
                  summary=[
                      'A hidden layer with a bend can draw a boundary that no straight line can. Without the bend, a stack of layers is still one weighted sum.',
                      'Backpropagation finds how the loss changes with every weight in one backward pass. The slope of tanh at a hidden value `h` is `1 - h²`.',
                      'Convolution slides one small filter over the picture. It is the kernel from OpenCV, with the numbers learned from examples.',
                      'On 100 test points, a drop from 96 right to 94 is the noise of that small set.',
                      'A digit reader that must answer with one of ten digits can be confident and still wrong. The same layers can read text, where a sentence has no fixed size.',
                  ])
