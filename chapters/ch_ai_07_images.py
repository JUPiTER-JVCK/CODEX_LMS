from more import *

blocks = [
    P('[Running Models](#ai-inference) left a language model writing one token after another on your own machine. Pictures are made in another way. Take a photo and add a little random noise. Then a little more. After a while nothing is left but snow. Now suppose somebody could show you, for any snowy picture, which way back leads to a slightly less snowy one. Start from pure snow that was never a photo, follow the directions step by step, and you arrive at a picture nobody has ever taken. That is how **diffusion models** make images, sound and video. This chapter lets you watch it happen in a world small enough to draw.'),
    H2('Diffusion in a world of two-pixel pictures', 'plane'),
    P('A photo with a million pixels is a list of a million numbers, or one point in a space with a million dimensions. Nearly all points in that space are snow. The pictures that make sense form thin, strangely shaped regions in it. We cannot draw a million dimensions. So take pictures with two pixels. Every possible picture is then a dot on a plane, and the regions that make sense can be anything we like, for example the letters below.'),
    WIDGET('diffuse'),
    TABLE(['Do this', 'And explain'], [
        ['Make noise, then Generate', 'Do the dots return to where they came from? Why not?'],
        ['Generate with 1, 3, 10 and 40 steps', 'Why are many small steps better than one large one?'],
        ['Tick “Show where the denoiser points” and generate slowly with 50 steps', 'At high noise all arrows point to the middle. When do they begin to disagree?'],
        ['Set “Room for invention” to 0', 'What does the tile “Exact copies” say, and what would that mean for photos of people?'],
        ['Choose a prompt, and guidance 0, then 1, then 5', 'What do you gain, and what do you lose?'],
    ]),
    H2('Training: guess what was added', 'train'),
    P('Nobody writes down the directions. A network learns them from a simple game. Take a training picture. Add a random amount of noise. Show the network the result and tell it how noisy it is. It has to say what the clean picture was. It is wrong, it is corrected, and the game starts again with another picture, some billions of times.'),
    P('At high noise the clean picture cannot be known. Many pictures could have led to this snow, and the best answer is their average, a grey blur. That is why the arrows in the lab all point to the middle at first. As the noise falls, fewer and fewer originals are possible, and the average becomes specific. Coarse things such as layout are decided early, and details late.'),
    RUN('''
    from math import exp
    # a world of one-pixel pictures: the training set has only dark (0.1) and bright (0.9) ones, more of them dark
    training = [0.1] * 70 + [0.9] * 30

    def best_guess(seen, noise):
        weights = [exp(-(seen - t) ** 2 / (2 * noise ** 2)) for t in training]
        return sum(w * t for w, t in zip(weights, training)) / sum(weights)

    print("noise   seen 0.30  seen 0.52  seen 0.70")
    for noise in [2.0, 0.5, 0.2, 0.05]:
        print(f"{noise:5}", *(f"{best_guess(s, noise):10.2f}" for s in (0.3, 0.52, 0.7)))
    '''),
    P('In the first row the guess hardly depends on what was seen: it is close to the average of all training pictures, 0.34. In the last row it has made up its mind. The interesting number is in the middle column at noise 0.2. The value 0.52 is a little closer to bright, and the guess is still nearer to dark, because there were more dark pictures in the training set. Whatever is common in the training data wins the doubtful cases. That is one source of the biases of image generators.'),
    H2('Guidance: obeying a prompt', 'guidance'),
    P('To steer the result, the network gets the prompt as an additional input. Then comes a trick with a large effect. Ask it twice, once with and once without the prompt. The difference between the two answers is the influence of the prompt. Exaggerate it: go from the answer without the prompt towards the one with it, and then further. This is **guidance**, and it is the slider that many programs call “prompt strength” or “CFG”.'),
    P('In the lab, guidance of 5 crowds the dots into the most typical corner of the group. With photos the same thing gives saturated colours, the same three faces, and every sunset like a postcard.'),
    EX('aiimg-ex-guidance', 'Guide a step', 'py',
       'Pictures are lists of numbers. `free` is the denoised guess without the prompt, `told` the one with it. Write `guided(free, told, g)`: from `free`, go g times the way to `told`. Then write `step(noisy, clean, sigma, next_sigma)`: the next picture lies between the guess and the noisy one, and keeps the share `next_sigma / sigma` of the distance.',
       '''
       def guided(free, told, g):
           return [f + g * (t - f) for f, t in zip(free, told)]

       def step(noisy, clean, sigma, next_sigma):
           keep = next_sigma / sigma
           return [c + keep * (n - c) for n, c in zip(noisy, clean)]
       ''',
       hints=['With g = 0 the prompt has no influence, with g = 1 you get exactly `told`.', 'If the next noise level is 0, the result is the clean guess.'],
       starter='def guided(free, told, g):\n    return told\n\ndef step(noisy, clean, sigma, next_sigma):\n    return clean',
       check='assert guided([0, 2], [1, 2], 0) == [0, 2]\nassert guided([0, 2], [1, 4], 1) == [1, 4]\nassert guided([0, 2], [1, 4], 3) == [3, 8]\nassert step([10, 0], [2, 4], 2.0, 0.0) == [2, 4]\nassert step([10, 0], [2, 4], 2.0, 1.0) == [6, 2]',
       why='With g = 1 you get the guess with the prompt, with g = 0 the one without. Above 1 the step goes **beyond** what the model believes, in the direction the prompt points. That makes pictures fit the prompt better and resemble each other more.'),
    H2('Latent diffusion: from two pixels to a million', 'latent'),
    TABLE(['Problem', 'Solution'], [
        ['A million numbers per step is slow', 'First compress the picture to a small **latent** with an encoder, diffuse there, and decode at the end.'],
        ['The network must understand “a red kite over a harbour”', 'A text encoder turns the prompt into vectors, and attention lets every image region look at them.'],
        ['Fifty steps take too long', 'Straighter paths (flow matching), and small models trained to imitate many steps in one to four.'],
        ['A video must not flicker', 'Treat time as a third direction and denoise all frames together.'],
        ['The text on the sign is wrong', 'Better text encoders, larger models, and training pictures described in detail'],
    ]),
    P('The same method generates sound, by treating a spectrogram as a picture, and proposes the shapes of molecules. A spectrogram is a picture of how the frequencies in a sound change over time. The wireless part explains it. Some current models mix it with the token-by-token approach of language models: a transformer plans the picture as a sequence, and a diffusion part paints it.'),
    H2('Vision: models that see', 'vision'),
    P('To let a language model look at a photo, cut the photo into squares of, say, 14 by 14 pixels, and turn each into a vector, just like a token. From then on the picture is a piece of text in a foreign language, and attention does the rest.'),
    RUN('''
    def picture_tokens(width, height, patch=14, merge=2, limit=1600):
        across, down = width // (patch * merge), height // (patch * merge)
        tokens = across * down
        if tokens > limit:                                   # too large: shrink the picture first
            scale = (limit / tokens) ** 0.5
            across, down = int(across * scale), int(down * scale)
        return across * down

    for name, w, h in [("icon", 64, 64), ("web page", 1280, 800), ("phone photo", 4032, 3024)]:
        n = picture_tokens(w, h)
        print(f"{name:12} {w} x {h}: about {n} tokens, one for every {round((w * h / n) ** 0.5)} x {round((w * h / n) ** 0.5)} pixels")
    '''),
    P('The numbers differ between models, and the consequence does not: a large photo is shrunk before the model sees it. Small print disappears. If the serial number on the label matters, crop the picture to the label. And do not rely on a vision model for exact counts or measurements. For those use the methods from [Computer Vision](#opencv).'),
    H2('Content Credentials: real or made?', 'provenance'),
    P('You can no longer tell by looking, and programs that claim to detect generated pictures are wrong too often to accuse anybody with. What helps is evidence from the other side: proof of where a picture **came from**. The C2PA standard, shown to users as Content Credentials, attaches a signed record to a file: this camera, this time, these edits. It works like the certificates in [TLS in one page](#networks/tls-in-one-page) and in [PKI](#crypto-pki), and a record is easy to remove. A missing record therefore proves nothing.'),
    CALLOUT('warn', 'Pictures of real people', 'Do not generate or alter pictures of real people in ways they would not agree to. In many countries it is illegal as well. The rule is simple: would you show it to them?'),
    H2('Practice', 'practice'),
    EX('aiimg-ex-best-guess', 'Average the possibilities', 'py',
       'A one-pixel training set has `dark` pictures of brightness 0.1 and `bright` pictures of brightness 0.9. At very high noise the denoiser’s guess sits near the average of the whole training set, not near the value that was seen. Write `nearer_brightness(dark, bright)` that returns `0.1` or `0.9`, whichever brightness that high-noise average is closer to. If the average is exactly halfway, return `0.1`. Print the result for 70 dark and 30 bright, and for 20 dark and 80 bright.',
       '''
       def nearer_brightness(dark, bright):
           average = (0.1 * dark + 0.9 * bright) / (dark + bright)
           return 0.1 if abs(average - 0.1) <= abs(average - 0.9) else 0.9

       print(nearer_brightness(70, 30))
       print(nearer_brightness(20, 80))
       ''',
       hints=['At high noise the guess follows how many training pictures of each brightness there are.', 'The Training section shows the average of this same one-pixel set.'],
       starter='def nearer_brightness(dark, bright):\n    return 0.9',
       check='''
       assert nearer_brightness(70, 30) == 0.1
       assert nearer_brightness(20, 80) == 0.9
       assert nearer_brightness(50, 50) == 0.1
       assert out.splitlines() == ["0.1", "0.9"], repr(out)
       ''',
       why='At high noise many originals are plausible, so the network predicts their average. Whatever is common in the training data wins the doubtful cases.'),
    EX('aiimg-ex-patch-count', 'Count the patches', 'py',
       'A phone photo is 4032 by 3024 pixels. The Vision section shrinks a picture when its patch grid would pass 1600 tokens, with patch 14 and merge 2. A serial-number label on that photo is 40 pixels wide. Write `label_fits_in_one_token(width, height, label_px)` that returns `True` when the label is no wider than the pixels one token covers after that shrink. Print the result for a 40-pixel label and for a 200-pixel label.',
       '''
       def label_fits_in_one_token(width, height, label_px):
           across, down = width // 28, height // 28
           tokens = across * down
           if tokens > 1600:
               scale = (1600 / tokens) ** 0.5
               across, down = int(across * scale), int(down * scale)
           token_px = (width / across) if across else width
           return label_px <= token_px

       print(label_fits_in_one_token(4032, 3024, 40))
       print(label_fits_in_one_token(4032, 3024, 200))
       ''',
       hints=['Work out how many tokens the photo becomes after the limit, then how many pixels of the original photo one token covers.', 'The Vision section says a large photo is shrunk before the model sees it.'],
       starter='def label_fits_in_one_token(width, height, label_px):\n    return False',
       check='''
       assert label_fits_in_one_token(4032, 3024, 40) is True
       assert label_fits_in_one_token(4032, 3024, 200) is False
       assert label_fits_in_one_token(64, 64, 40) is False
       assert out.splitlines() == ["True", "False"], repr(out)
       ''',
       why='Large photos are shrunk before the model sees them, which is why small text and serial numbers are easy to misread unless you crop to what matters.'),
    EX('aiimg-ex-denoise-step', 'Take one denoising step', 'py',
       'Diffusion moves from noisy towards clean one step at a time. For equal-length lists `noisy` and `clean`, with noise levels `sigma` and `next_sigma`, write `step(noisy, clean, sigma, next_sigma)` that moves one step from the current noisy picture towards the denoiser’s guess.',
       '''
       def step(noisy, clean, sigma, next_sigma):
           keep = next_sigma / sigma
           return [c + keep * (n - c) for n, c in zip(noisy, clean)]
       ''',
       hints=['When `next_sigma` is zero, the result should be the clean guess.', 'The two-pixel diffusion section shows why generation uses many small moves from snow back towards a picture rather than one jump.'],
       starter='def step(noisy, clean, sigma, next_sigma):\n    return clean',
       check='''
       assert step([10, 0], [2, 4], 2.0, 0.0) == [2, 4]
       assert step([10, 0], [2, 4], 2.0, 1.0) == [6, 2]
       assert step([8, 8], [0, 0], 4.0, 2.0) == [4, 4]
       ''',
       why='Generation repeats many small steps like this. Each one removes a little noise while staying close to what the denoiser believes is underneath.'),
    EX('aiimg-ex-guided-scale', 'Strength of the prompt', 'py',
       '**Guidance** exaggerates how much the prompt steers the denoised guess. Given equal-length lists `free` (without the prompt) and `told` (with it), write `guided(free, told, g)` that applies guidance at strength `g` the way the Guidance section defines.',
       '''
       def guided(free, told, g):
           return [f + g * (t - f) for f, t in zip(free, told)]
       ''',
       hints=['With `g` = 0 the prompt should have no effect; with `g` = 1 you should get exactly `told`.', 'The Guidance section defines how `free`, `told` and `g` combine.'],
       starter='def guided(free, told, g):\n    return told',
       check='''
       assert guided([0, 2], [1, 2], 0) == [0, 2]
       assert guided([0, 2], [1, 4], 1) == [1, 4]
       assert guided([0, 2], [1, 4], 3) == [3, 8]
       ''',
       why='Guidance trades variety for obedience. That is why high settings make many generated pictures look alike.'),
    CHECK('aiimg-check', 'Check your understanding',
          Q('What does the network in a diffusion model learn?', [('To guess the clean picture behind a noisy one', True), ('To draw a picture in one go', False), ('To copy the training pictures', False)], 'Generation repeats that guess with less and less noise.'),
          Q('At very high noise the best guess is a blur. Why?', [('Many originals are possible, and their average is a blur', True), ('The network is too small', False)], 'With less noise fewer originals remain possible.'),
          Q('You raise the guidance and all results begin to look alike. Why?', [('Guidance pushes towards what is most typical for the prompt', True), ('The random numbers ran out', False)], 'You trade variety for obedience.'),
          Q('A model misreads a serial number in a 12-megapixel photo. What do you try first?', [('Crop to the label', True), ('Ask it to try harder', False)], 'The photo was shrunk before the model saw it.')),
    H2('See it for real: a few steps on your own machine', 'real'),
    P('The library `diffusers` runs open image models. On a Mac with Apple silicon use `mps`. The first run downloads several gigabytes, so read the licence and the size on the model’s page first.'),
    FILE('paint.py', '''
    # python3 -m pip install diffusers transformers accelerate torch
    import torch
    from diffusers import AutoPipelineForText2Image

    device = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
    pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", torch_dtype=torch.float16 if device != "cpu" else torch.float32)
    pipe = pipe.to(device)
    generator = torch.Generator("cpu").manual_seed(7)            # the same seed gives the same snow
    picture = pipe("a red kite above a harbour, woodcut", num_inference_steps=2, guidance_scale=0.0, generator=generator).images[0]
    picture.save("kite.png")
    '''),
    P('Change the seed and nothing else, then the number of steps and nothing else. Two excellent explanations: Lilian Weng’s [What are Diffusion Models?](https://lilianweng.github.io/posts/2021-07-11-diffusion-models/) for the mathematics, and the original [DDPM paper](https://arxiv.org/abs/2006.11239).'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('You now know what happens inside the large models. Most programs only send them a request, and the model runs on somebody else’s machine. Next: [AI APIs: Requests, Streams and Gateways](#ai-apis) is about that request: what it contains, what it costs and what can go wrong.'),
]

CHAPTER = chapter('ai-images', 'Images from Noise: Diffusion and Vision',
                  'Watch a diffusion model work in a world of two-pixel pictures, then scale the idea up.', 'ai-inference', 80,
                  ['Explain generation as repeated denoising', 'Say what steps, seed and guidance do', 'Describe how a language model reads a photo', 'Judge claims about the origin of a picture'],
                  blocks, [('diffusion model', 'a model that generates by removing noise step by step'),
                           ('denoiser', 'a network that guesses the clean picture behind a noisy one'),
                           ('guidance', 'exaggerating the difference a prompt makes'),
                           ('latent', 'a compressed representation in which the picture is generated'),
                           ('seed', 'the number that fixes the random starting noise'),
                           ('patch', 'a small square of an image that is treated like a token'),
                           ('Content Credentials', 'a signed record of how a picture was made and edited')],
                  part='ai', file='40b-07-images.gm',
                  needs=['ai-transformer', 'opencv', 'ml-neural'],
                  summary=[
                      'A diffusion model starts from noise and follows a denoiser back towards a picture, one small step at a time.',
                      'Guidance exaggerates the difference a prompt makes. A latent is a compressed representation in which the picture is generated.',
                      'A language model reads a photo as patches treated like tokens. A large photo is shrunk before the model sees it.',
                      'Content Credentials attach a signed record of where a picture came from. A missing record proves nothing.',
                      'AI APIs is about the request to a model that runs on somebody else’s machine.',
                  ])
