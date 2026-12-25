from more import *

blocks = [
    P('[Inside a Transformer](#ai-transformer) opened a small model that continues a text, and that is all it does. A freshly trained language model is not an assistant. Ask it “What is the capital of France?” and it may continue with “What is the capital of Spain? What is the capital of Italy?”, because on the web such questions come in lists. This chapter follows a model from there to a helpful assistant, and shows the one part of the journey you can do yourself: teaching an existing model a new habit, on a laptop, in four minutes.'),
    H2('From pretraining to assistant: four stages', 'stages'),
    TABLE(['Stage', 'Learns from', 'Result', 'Who can afford it'], [
        ['**Pretraining**', 'trillions of tokens of text and code', 'knows language and a great deal about the world, continues any text', 'a few companies and institutes'],
        ['**Instruction tuning**', 'thousands of good conversations', 'answers instead of continuing', 'any team'],
        ['**Preference training**', 'pairs of answers, one better than the other', 'prefers clear, honest and harmless answers', 'any team with patience'],
        ['**Reinforcement learning**', 'tasks with a checkable result: tests pass, the sum is right', 'tries, checks and corrects itself', 'teams with many machines'],
    ]),
    P('All four use the same machinery you saw in [Neural Networks](#ml-neural): predict, measure the error, pass the blame back, adjust the weights. What changes is the source of the error.'),
    H2('Training cost: how much is a lot?', 'scale'),
    P('The size of a model, the amount of text and the computing time belong together. A common rule of thumb from 2022 says: about twenty training tokens for every weight. Later models use many more, because training happens once and running happens a billion times, so a smaller, longer-trained model is cheaper in the end.'),
    RUN('''
    def training(weights, tokens, chip_ops=4e14, chips=1000):
        operations = 6 * weights * tokens                        # forwards and backwards, for every token
        days = operations / (chip_ops * chips) / 86400
        return operations, days

    for name, weights, tokens in [("BitGPT in this book", 4e5, 2e7), ("7 billion", 7e9, 2e12), ("70 billion", 70e9, 15e12)]:
        ops, days = training(weights, tokens)
        print(f"{name:20} {ops:.0e} operations, {days:9.4f} days on 1,000 chips, {days * 1000:10.2f} chip-days")
    '''),
    P('The factor 6 is an estimate: two operations per weight going forwards and four coming back. The small model in this book took ten minutes on an ordinary processor. A large one occupies thousands of graphics cards for weeks, and most of the money goes into experiments before that final run.'),
    H2('Fine-tuning: teach a habit', 'finetune'),
    P('Suppose your company labels its devices in its own way: `HA-SW-014` is switch 14 at Harbour. You want a small model that turns any phrasing into a label. A prompt with the rules would do, and you should try that first. But a small, cheap model that has **learned** the rule needs no prompt, answers instantly and runs on a machine without internet.'),
    P('You need examples: questions as people really ask them, with perfect answers. The script writes 400, keeps 40 aside, and stores one conversation per line.'),
    FILE('make_data.py', '''
    import json, random
    random.seed(1)
    kinds = {"router": "RT", "switch": "SW", "access point": "AP", "camera": "CM"}
    sites = {"East": "EA", "West": "WE", "North": "NO", "Harbour": "HA"}
    rows = []
    for _ in range(400):
        kind, site, n = random.choice(list(kinds)), random.choice(list(sites)), random.randint(1, 99)
        ask = random.choice(["Name the {k} number {n} in {s}.", "What is the label of {k} {n} at {s}?", "Label for {s} {k} no. {n}, please."]).format(k=kind, s=site, n=n)
        rows.append({"messages": [{"role": "user", "content": ask}, {"role": "assistant", "content": f"{sites[site]}-{kinds[kind]}-{n:03}"}]})
    with open("train.jsonl", "w") as f:
        f.writelines(json.dumps(r) + "\\n" for r in rows[:360])
    with open("test.jsonl", "w") as f:
        f.writelines(json.dumps(r) + "\\n" for r in rows[360:])
    '''),
    H2('LoRA: change a little of everything', 'lora'),
    P('Training all weights of a model needs several times its size in memory. **LoRA** leaves the original weights untouched. Next to each large table W it puts two thin ones, A and B, whose product is added to W. Only A and B are trained.'),
    ASCII('''
             W  (frozen)                     A          B
        ┌───────────────────┐             ┌──┐   ┌───────────────────┐
        │                   │             │  │   │                   │  8 rows
        │    576 × 576      │      +      │  │ × └───────────────────┘
        │  331,776 numbers  │             │  │
        │                   │             │  │        9,216 numbers
        └───────────────────┘             └──┘
                                       8 columns
    '''),
    P('Why should so little be enough? A new habit is a small change of direction, not new knowledge. Seen as a table, such a change is well described by a few of its strongest components, exactly like the picture in the [SVD lab](#ml-unsup). The number of components is the **rank**.'),
    RUN('''
    def lora(width_in, width_out, rank):
        return rank * (width_in + width_out), width_in * width_out

    for rank in [4, 8, 64]:
        small, full = lora(576, 576, rank)
        print(f"rank {rank:2}: {small:7,} trained numbers instead of {full:,} ({small / full:.1%})")

    # the model below: 30 layers, two tables each, 576 wide; the second one is only 192 wide on its output side
    print("whole adapter:", f"{30 * (lora(576, 576, 8)[0] + lora(576, 192, 8)[0]):,}")
    '''),
    P('The script trains such an adapter for SmolLM2, a model with 135 million weights. It ran for three and a half minutes on three processor cores, without a graphics card.'),
    FILE('finetune.py', '''
    # python3 -m pip install torch transformers datasets peft trl
    from datasets import load_dataset
    from peft import LoraConfig
    from trl import SFTConfig, SFTTrainer

    data = load_dataset("json", data_files={"train": "train.jsonl", "test": "test.jsonl"})
    trainer = SFTTrainer(
        model="HuggingFaceTB/SmolLM2-135M-Instruct",
        train_dataset=data["train"],
        peft_config=LoraConfig(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"]),
        args=SFTConfig(output_dir="labels-lora", num_train_epochs=2, per_device_train_batch_size=8,
                       learning_rate=1e-3, logging_steps=15, report_to="none", use_cpu=True),
    )
    trainer.model.print_trainable_parameters()
    trainer.train()
    trainer.save_model()
    '''),
    TEXT('''
    trainable params: 460,800 || all params: 134,975,808 || trainable%: 0.3414
    {'loss': '3.296',  …, 'epoch': '0.3333'}
    {'loss': '1.55',   …, 'epoch': '0.6667'}
    {'loss': '0.7349', …, 'epoch': '1'}
    {'loss': '0.4707', …, 'epoch': '1.333'}
    {'loss': '0.3647', …, 'epoch': '1.667'}
    {'loss': '0.3412', …, 'epoch': '2'}
    '''),
    P('A falling loss is pleasant and proves little. A model with enough weights can learn 360 examples by heart and still fail on the next one, which is called [overfitting](#ml/generalisation). The 40 questions that were set aside decide.'),
    FILE('try_it.py', '''
    import json, os
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    name = "HuggingFaceTB/SmolLM2-135M-Instruct"
    tok = AutoTokenizer.from_pretrained(name)
    base = AutoModelForCausalLM.from_pretrained(name)
    tests = [json.loads(line)["messages"] for line in open("test.jsonl")]

    def score(model):
        right = 0
        for ask, want in tests:
            ids = tok.apply_chat_template([ask], add_generation_prompt=True, return_tensors="pt", return_dict=True)
            out = model.generate(**ids, max_new_tokens=16, do_sample=False)
            said = tok.decode(out[0, ids.input_ids.shape[1]:], skip_special_tokens=True).strip()
            right += said == want["content"]
        return right, said

    print("before:", score(base))
    print("after: ", score(PeftModel.from_pretrained(base, "labels-lora")))
    print("adapter:", os.path.getsize("labels-lora/adapter_model.safetensors") // 1024, "KB")
    '''),
    TEXT('''
    before: (0, 'The switch number 91 in North is 91.')
    after:  (36, 'NO-SW-091')
    adapter: 1815 KB
    '''),
    P('From 0 to 36 of 40, with a file of less than two megabytes. Four are still wrong. For a label on a device that is four too many, and three lines of ordinary code would get all forty right. Keep both thoughts. Fine-tuning works, and it is often the wrong tool.'),
    H2('Prompt, retrieval or fine-tuning? Which tool for which problem', 'when'),
    P('The first two rows look ahead. Retrieval is built in [Retrieval](#ai-rag). A schema and examples are the subject of [Prompts, Structured Output and Context](#ai-context).'),
    TABLE(['Your problem', 'First try', 'Because'], [
        ['It does not know our facts', '[retrieval](#ai-rag)', 'Facts change. Training them in is slow, unreliable and hard to undo.'],
        ['It ignores the format', 'a schema, two examples', 'Works today, costs nothing. [Structured output](#ai-context/structured) and few-shot examples come later.'],
        ['It needs an exact rule', 'ordinary code', 'A rule you can write down should be written down.'],
        ['The tone is never quite right, in thousands of texts', 'fine-tuning', 'Style is easy to show and hard to describe.'],
        ['It works, but it is too slow or too expensive', 'fine-tune a small model on the outputs of a large one', 'This is called distillation. Check the provider’s terms first.'],
        ['It is not clever enough', 'a larger model', 'Fine-tuning does not add intelligence.'],
    ]),
    H2('Preference training: better and worse', 'preferences'),
    P('What is a good answer to “Explain firewalls to my grandmother”? Hard to write down, easy to recognise. So show people two answers and ask which is better. **Direct preference optimisation**, DPO, takes such pairs and shifts the model so that the preferred answer becomes more likely compared with the other.'),
    RUN('''
    from math import exp, log

    def dpo_loss(good_new, bad_new, good_old, bad_old, beta=0.1):
        """Log-probabilities of both answers, under the model being trained and under the original."""
        margin = (good_new - good_old) - (bad_new - bad_old)          # how far preferences have moved
        return -log(1 / (1 + exp(-beta * margin)))

    print("nothing changed    ", round(dpo_loss(-40, -38, -40, -38), 3))
    print("good got likelier  ", round(dpo_loss(-30, -38, -40, -38), 3))
    print("both got likelier  ", round(dpo_loss(-30, -28, -40, -38), 3))
    print("wrong way round    ", round(dpo_loss(-50, -28, -40, -38), 3))
    '''),
    P('The third line is the interesting one. Making both answers more likely earns nothing. Only the difference counts. And since people prefer confident, friendly, long answers, a model trained this way may learn to be confident, friendly and long, whether or not it is right. Every way of measuring “good” teaches the model to please the measurement.'),
    H2('Reinforcement learning: learning by doing', 'rl'),
    P('For mathematics, code and tasks with tools there is a better judge than taste: the result. Let the model try a problem many times. Attempts that pass the tests are reinforced, the others weakened. With enough attempts, models discover habits nobody showed them: checking a result, trying another way, starting again. This is how today’s reasoning models came about.'),
    P('The danger is again the measurement. A model rewarded for passing tests may learn to change the tests. The countermeasures are hidden tests, reading transcripts, and never rewarding what you have not looked at. Hidden tests are cases the model never sees while it is rewarded. A transcript is the full record of one run. [Evaluating AI](#ai-evals) comes back to tests that can no longer be trusted.'),
    H2('Training data: good data, briefly', 'data'),
    UL('**A few hundred excellent examples beat ten thousand mediocre ones.** The model copies the average, including its mistakes.',
       '**Cover the edges.** Include questions it should refuse, answer with “I don’t know”, or answer with a question.',
       '**Remove duplicates**, also between training and test data. Otherwise the test is a memory test.',
       '**No personal data and no secrets.** A model can repeat what it was trained on, word for word.',
       '**Write down where every example came from** and whether you were allowed to use it.'),
    EX('aitr-ex-clean', 'Clean a data set', 'py',
       'Write `clean(rows, test)`. Both are lists of `(question, answer)`. Two questions count as the same if they are equal after lower-casing and removing everything except letters and digits. Return the rows without empty answers, without repeated questions (keep the first), and without any question that also occurs in `test`.',
       '''
       def clean(rows, test):
           def key(q):
               return "".join(c for c in q.lower() if c.isalnum())
           seen = {key(q) for q, _ in test}
           kept = []
           for q, a in rows:
               k = key(q)
               if a.strip() and k not in seen:
                   seen.add(k)
                   kept.append((q, a))
           return kept
       ''',
       hints=['Start the set of seen questions with those of the test set.', '`"   ".strip()` is empty.'],
       starter='def clean(rows, test):\n    return rows',
       check='rows = [("What is DNS?","a"),("what is dns","b"),("Empty?","  "),("Leaked!","x"),("New one","y")]\nassert clean(rows, [("leaked","z")]) == [("What is DNS?","a"),("New one","y")]\nassert clean([], []) == []\nassert len(rows) == 5',
       why='A question that is also in the test is not learning but copying down the answers. The comparison ignores case and punctuation, because such copies are rarely identical letter by letter. Copies in other words still slip through.'),
    H2('Practice', 'practice'),
    CHECK('aitr-check', 'Check your understanding',
          Q('Your price list changes every week. How do you get it into the assistant?', [('Retrieval or a tool that reads the list', True), ('Fine-tuning every week', False)], 'Facts that change belong in a source you can update.'),
          Q('What does LoRA train?', [('Two thin tables next to each large one', True), ('Only the last layer', False), ('A smaller copy of the model', False)], 'The original weights stay as they are, so one model can serve many adapters.'),
          Q('Training loss falls to nearly zero. What have you shown?', [('Only that the model can repeat its training examples', True), ('That it will work for customers', False)], 'Look at examples it has not seen.'),
          Q('Why does DPO compare with the original model?', [('So that only the change in preference counts', True), ('To save memory', False)], 'Otherwise the model could win by making everything more likely.')),
    PROJECT('aitr-project', 'Beat your own baseline', 'advanced', 120, ['fine-tuning', 'evaluation', 'data'],
            H3('Repeat the experiment'), P('Run the three scripts. Note the result and look at the wrong answers. What do they have in common?'),
            H3('Improve the data, not the settings'), P('Add 200 examples of the kind that goes wrong. Train again and compare on the same 40 questions, case by case.'),
            H3('Compare honestly'), P('Write the rule as a Python function with a regular expression, and as a prompt with three examples for a larger model. Make one table: right answers, time per answer, hours of work. Which one would you put into production?')),
    H2('See it for real: keep reading', 'real'),
    P('The versions used here were trl 1.20, peft 0.22 and transformers 5.27. On Apple silicon, [MLX LM](https://github.com/ml-explore/mlx-lm) does the same faster, with `mlx_lm.lora --train`. The [LoRA paper](https://arxiv.org/abs/2106.09685) is short and readable, and so is the one on [DPO](https://arxiv.org/abs/2305.18290).'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('You have a model that does what you want. Does it fit on your computer, and how fast does it answer? Next: [Running Models: Memory, Speed and Cost](#ai-inference) lets you predict both before you download anything.'),
]

CHAPTER = chapter('ai-train', 'Training and Fine-Tuning',
                  'From raw text to an assistant, and a real fine-tuning run that fits on a laptop.', 'ai-transformer', 40,
                  ['Name the stages that turn a text predictor into an assistant', 'Fine-tune a small model and measure the result', 'Decide between prompting, retrieval, code and fine-tuning', 'Explain what preference training rewards'],
                  blocks, [('pretraining', 'learning to predict the next token of a very large amount of text'),
                           ('fine-tuning', 'continuing the training of a finished model on your own examples'),
                           ('LoRA (model training)', 'training two thin tables next to each large one instead of the table itself'),
                           ('rank', 'the number of components in a LoRA adapter'),
                           ('distillation', 'training a small model on the answers of a large one'),
                           ('DPO', 'training on pairs of answers so that the better one becomes relatively more likely'),
                           ('reward hacking', 'scoring well on the measurement without doing the task')],
                  part='ai', file='40b-06-train.gm',
                  needs=['ai-transformer', 'ml-neural', 'ml-unsup'],
                  summary=[
                      'Pretraining, instruction tuning, preference training and reinforcement learning turn a text predictor into an assistant. What changes is the source of the error.',
                      'LoRA trains two thin tables next to each large one. The rank is the number of components in that adapter.',
                      'Fine-tuning is often the wrong tool. Facts that change belong in retrieval. Format belongs in a schema and examples.',
                      'DPO rewards the preferred answer relative to the other. Hidden tests and transcripts guard reinforcement learning against reward hacking.',
                      'Running Models predicts whether the finished model fits on your computer and how fast it can answer.',
                  ])
