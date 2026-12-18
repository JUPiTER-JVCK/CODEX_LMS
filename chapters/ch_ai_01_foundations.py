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
    H2('Check an open-weight file', 'gguf'),
    P('GGUF packages model tensors and typed key-value metadata. Its header has a magic number, format version, tensor count and metadata count. The metadata can describe architecture and tokenisation. Tensor information records shape, type and offset. Validate lengths and offsets before you read arbitrary data. See [File Formats](#formats) for the same binary-reading habits.'),
    P('Quantisation encodes weights with fewer bits per parameter. The raw estimate is parameters × bits ÷ 8; block scales, tensor alignment, metadata and non-quantised tensors add overhead. During inference leave space for the runtime and the key/value cache, which grows with context length, layer count and model layout. A model can fit on disk and still exceed available RAM or VRAM.'),
    WIDGET('aigguf'),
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
       '''),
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
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Continue to [AI APIs](#ai-apis) for requests, usage and streams.'),
]
CHAPTER = chapter('ai-foundations', 'AI Foundations: Models, Tokens and Weights',
                  'Budget context and read the file that holds a local model.', 'terraform', 70,
                  ['Explain LLM inference', 'Calculate a token budget', 'Read and size a GGUF file'],
                  blocks, [('BPE', 'byte-pair encoding, a tokenisation method that merges ranked pairs'),
                           ('quantisation', 'encoding values at reduced precision'),
                           ('KV cache', 'stored attention keys and values for tokens already processed')],
                  part='ai', file='40b-01-ai-foundations.gm')
