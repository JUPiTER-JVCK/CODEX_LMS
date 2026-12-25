from more import *

blocks = [
    P('[AI APIs](#ai-apis) put a server of your own between the user and a model. What you put into that request still decides the answer. Two people use the same model on the same day. One gets a vague essay. The other gets a table that can be pasted into a report. The difference is what they put in. A model knows nothing about you, your company or your purpose. Whatever it should take into account has to be in its **context**, the text it reads before it answers. This chapter treats that text as an engineering product: with a specification, a budget and tests.'),
    H2('Writing a prompt: a note to a new colleague', 'brief'),
    P('Imagine a very capable person who started this morning. They know the trade and nothing about your project. What would you have to tell them so that they need not come back with questions? That is the prompt.'),
    TABLE(['Leave it out and you get', 'Tell them'], [
        ['an answer for nobody in particular', '**Who reads it and what for.** “For a customer whose router we are replacing. They are annoyed and not technical.”'],
        ['a guess', '**The facts.** Paste the log, the policy, the numbers. Do not hint at them.'],
        ['five paragraphs', '**The shape.** “Three sentences, then the appointment on its own line.”'],
        ['invented details', '**What to do when something is missing.** “If the date is not in the ticket, ask for it.”'],
        ['your rule applied where it makes no sense', '**The reason.** “No product codes, because the customer cannot see our catalogue.”'],
    ]),
    P('The last row is worth a second look. A bare rule is followed to the letter. A rule with its reason can be applied to cases you did not think of. Shouting does not help either. “IMPORTANT: NEVER …” in capitals makes current models over-careful in all the neighbouring cases.'),
    H3('Before and after'),
    TEXT('''
    Write a reply to this ticket.
    '''),
    TEXT('''
    Write a reply to the customer in the ticket below.

    Background: we replace the router tomorrow. The technician needs access to the
    cellar for about 30 minutes. The customer has already complained twice about
    late appointments, so a precise time matters more to them than politeness.

    Write at most five sentences, in plain words without product names, because the
    customer does not know our catalogue. End with the appointment on a line of its own.
    If the ticket does not say how to reach the cellar, ask for it.

    <ticket>
    …
    </ticket>
    '''),
    P('The tags round the ticket are not magic. They show clearly where your words end and somebody else’s begin, which the model needs for reading and you need for safety.'),
    H2('Few-shot examples: show one, explain the edge', 'examples'),
    P('For a fixed format, two or three examples say more than a page of rules. Choose them with care: a model copies everything they have in common, including what you did not intend. If all your examples are about routers, it will be surprised by a printer. If all end with a joke, so will the next answer. Include the awkward case, the one where a field is empty.'),
    H2('Structured output: answers for programs', 'structured'),
    P('If a program reads the answer, do not ask politely for JSON. Give the API a **schema**. That description is a JSON Schema: a statement of which JSON values are allowed. The provider then restricts the choice of tokens so that the result fits the schema. This is called structured output, and all large providers and local runtimes offer it in some form.'),
    JSON_('''
    {
      "type": "object",
      "additionalProperties": false,
      "required": ["device", "problem", "urgency", "evidence"],
      "properties": {
        "device":   {"type": ["string", "null"], "description": "Name as written in the ticket, null if none is named"},
        "problem":  {"type": "string", "enum": ["no_connection", "slow", "billing", "other"]},
        "urgency":  {"type": "integer", "description": "1 can wait, 3 somebody cannot work"},
        "evidence": {"type": "string", "description": "The sentence from the ticket that supports the choice, word for word"}
      }
    }
    '''),
    P('Three details carry most of the quality. `null` is allowed, so that nothing has to be invented. There is an `other`, so that a strange ticket is not squeezed into a wrong box. And `evidence` asks for a quotation, which a program can check: is this sentence really in the ticket?'),
    RUN('''
    import json

    ticket = "Since Monday the till in the canteen loses its connection every ten minutes. We cannot take cards."
    answers = [
        '{"device": "till", "problem": "no_connection", "urgency": 3, "evidence": "We cannot take cards."}',
        '{"device": "till", "problem": "no_connection", "urgency": 3, "evidence": "The customer is losing money."}',
        '{"device": "till", "problem": "network", "urgency": 9, "evidence": "every ten minutes"}',
        '{"device": "till", "problem": "no_conn',
    ]

    def check(text):
        try:
            a = json.loads(text)
        except json.JSONDecodeError:
            return "not JSON. Was the answer cut off by the output limit?"
        if a["problem"] not in {"no_connection", "slow", "billing", "other"}:
            return f"unknown problem {a['problem']!r}"
        if not 1 <= a["urgency"] <= 3:
            return f"urgency {a['urgency']} is out of range"
        if a["evidence"] not in ticket:
            return "the quotation is not in the ticket"
        return "ok"

    for text in answers:
        print(check(text))
    '''),
    P('A schema guarantees the form and never the content. The second answer fits any schema and still contains an invention. So check the content in code: ranges, quotations, IDs that must exist. If a check fails, send the message back to the model once, and after that to a person.'),
    CALLOUT('note', 'It can still fail', 'Output may be cut off at the token limit, the model may decline, or the provider may report that no valid output was produced. Read the stop reason before you read the content.'),
    H2('Context budget: what helps, not what fits', 'budget'),
    P('Windows of a million tokens invite you to put everything in. Three things speak against it. You pay for every token in every request. Reading takes time. And the one important sentence becomes harder to find among a thousand unimportant ones. The question is not what fits, it is what helps.'),
    TABLE(['Part', 'Changes', 'Place'], [
        ['Role, rules, output format', 'almost never', 'first, so that it can be cached'],
        ['Tool descriptions', 'rarely', 'right after, always in the same order'],
        ['Documents for this task', 'per task', 'then'],
        ['Conversation so far', 'every turn', 'appended, never edited'],
        ['The current question', 'every turn', 'last, close to the answer'],
    ]),
    EX('aictx-ex-pack', 'Pack a context', 'py',
       'Write `pack(must, nice, budget)`. Both are lists of `(name, tokens)`. Everything in `must` goes in. If that alone exceeds the budget, raise `ValueError`. Then add items from `nice`, which is sorted from most to least useful, and skip those that no longer fit. Return `(names, tokens_used)`.',
       '''
       def pack(must, nice, budget):
           names = [n for n, _ in must]
           used = sum(t for _, t in must)
           if used > budget:
               raise ValueError(f"required parts need {used} tokens, budget is {budget}")
           for name, tokens in nice:
               if used + tokens <= budget:
                   names.append(name)
                   used += tokens
           return names, used
       ''',
       hints=['An item that is too large does not end the search. A smaller one after it may still fit.'],
       starter='def pack(must, nice, budget):\n    return [n for n, _ in must + nice], 0',
       check='''
       assert pack([("rules", 300)], [("doc a", 500), ("doc b", 900), ("doc c", 150)], 1000) == (["rules", "doc a", "doc c"], 950)
       assert pack([], [], 10) == ([], 0)
       try:
           pack([("rules", 300)], [], 200)
       except ValueError:
           pass
       else:
           raise AssertionError("dropping the rules silently is the worst outcome")
       ''',
       why='The rules and the question must never be dropped in silence, so exceeding the budget there is an error. Among the optional things, skipping a large one makes room for two small ones. Whether that is better depends on what is in it.'),
    H2('Compaction: long tasks, forget on purpose', 'long'),
    P('An assistant that works for an hour fills any window with old file listings and abandoned ideas. There are four ways to keep it going, and most systems combine them.'),
    TABLE(['Technique', 'What happens', 'What you lose'], [
        ['Clear old tool results', 'A listing from an hour ago is replaced by “removed, run it again if needed”', 'Nothing that cannot be fetched again'],
        ['Compact', 'The conversation so far is summarised, and the summary replaces it', 'Details that seemed unimportant. Say in advance what must survive: decisions, file names, open questions.'],
        ['Take notes', 'The assistant writes facts into a file and reads it when needed', 'Little, if the notes are kept tidy'],
        ['Delegate', 'A second model with an empty context reads twenty documents and returns one paragraph', 'You see only what it thought worth reporting'],
    ]),
    P('A note file is also what makes a task survive a crash or a weekend. Write into it what a stranger would need in order to continue.'),
    H2('Prompts as code: treat them like a program', 'prompts-as-code'),
    P('A prompt is part of your program. It belongs in version control, with a history that says why a sentence was added. When a model is replaced by its successor, prompts written to work round the old one’s weaknesses become ballast: “think step by step”, “do not be lazy”, ten rules against a habit nobody has any more. Remove one at a time and look at your tests.'),
    P('So you need tests. Twenty real inputs with a note of what a good answer must contain are enough to begin with. They turn “I think this version is better” into a number. How far you may trust that number is the subject of [Evaluating AI](#ai-evals).'),
    EX('aictx-ex-regress', 'Compare two prompt versions', 'py',
       'Each version was run on the same inputs. `old` and `new` map an input name to `True` (passed) or `False`. Write `compare(old, new)`, which returns two sorted lists: inputs that were fixed and inputs that broke.',
       '''
       def compare(old, new):
           fixed = sorted(k for k in old if new[k] and not old[k])
           broke = sorted(k for k in old if old[k] and not new[k])
           return fixed, broke
       ''',
       hints=['The total can be equal while five things were fixed and five others broke.'],
       starter='def compare(old, new):\n    return [], []',
       check='assert compare({"a":True,"b":False,"c":True},{"a":True,"b":True,"c":False}) == (["b"],["c"])\nassert compare({"x":True},{"x":True}) == ([],[])\nassert compare({"z":False,"y":False},{"z":True,"y":True}) == (["y","z"],[])',
       why='Two versions with the same score can differ in twenty cases. The list of what broke is the one to read, because those are the people who will write to you tomorrow.'),
    H2('Practice', 'practice'),
    CHECK('aictx-check', 'Check your understanding',
          Q('The model invents a delivery date that is not in the order. What is the best first change?', [('Allow null for the date and say when to use it', True), ('Write “DO NOT INVENT” in capitals', False), ('Ask twice', False)], 'If the format demands a date, the model will produce one. Give it a truthful way out.'),
          Q('Structured output returns valid JSON. What do you still have to check?', [('Whether the content is true and within range', True), ('Nothing', False)], 'A schema guarantees the form only.'),
          Q('Where does the current date belong in a prompt that is sent a thousand times a day?', [('Near the end', True), ('In the first line', False)], 'Everything after the first difference is read again at full price.'),
          Q('After a change, 18 of 20 tests pass, as before. Is the new prompt equivalent?', [('Not necessarily, other tests may fail now', True), ('Yes', False)], 'Compare test by test. Two fixed and two broken gives the same total.')),
    PROJECT('aictx-project', 'A prompt with a specification', 'basics', 60, ['prompt design', 'structured output', 'testing'],
            H3('Collect twenty inputs'), P('Take real, harmless texts: product reviews, public bug reports, your own old notes. Include three awkward ones: empty, in another language, about something else.'),
            H3('Write the schema first'), P('Decide which program or person uses the output and which fields they need. Add a way to say “not stated”.'),
            H3('Three rounds'), P('Write the prompt, run all twenty, read every answer. Change one thing. Keep a table with one row per input and one column per version, and stop when a change breaks as much as it fixes.')),
    H2('See it for real: structured output on your machine', 'real'),
    P('Ollama accepts a JSON Schema in the field `format`, so you can try all of this without an account.'),
    SH('''
    curl -s http://localhost:11434/api/chat -d '{
      "model": "qwen3:4b", "stream": false,
      "messages": [{"role": "user", "content": "Ticket: the till loses its connection every ten minutes. Classify it."}],
      "format": {"type": "object", "required": ["problem", "urgency"],
                 "properties": {"problem": {"type": "string", "enum": ["no_connection", "slow", "billing", "other"]},
                                "urgency": {"type": "integer"}}}
    }' | jq -r .message.content
    '''),
    P('The large providers document the same idea as [structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) (Claude) and [structured outputs](https://platform.openai.com/docs/guides/structured-outputs) (OpenAI). Their guides on prompting change with every model generation, so read the one for the model you use.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Retrieval](#ai-rag) finds the right documents to put into the context.'),
]

CHAPTER = chapter('ai-context', 'Prompts, Structured Output and Context',
                  'Give a model what a new colleague would need, get output a program can use, and test it.', 'ai-apis', 45,
                  ['Write a request that needs no follow-up question', 'Get validated output with a schema', 'Order and budget a context', 'Compare prompt versions with a test set'],
                  blocks, [('context', 'everything a model reads before it answers'),
                           ('structured output', 'restricting a model’s output to a given schema'),
                           ('few-shot examples', 'sample inputs and outputs placed in the prompt'),
                           ('compaction', 'replacing a long conversation by a summary so that work can continue'),
                           ('context budget', 'a planned limit for each part of the context'),
                           ('regression', 'something that worked before a change and does not work after it')],
                  part='ai', file='40b-021-context.gm', level='core',
                  needs=['ai-apis', 'ai-inference', 'ai-foundations'],
                  summary=[
                      'A prompt is a note to a new colleague: who reads it, the facts, the shape, what to do when something is missing, and the reason for a rule.',
                      'Structured output uses a JSON Schema. A schema guarantees the form and never the content.',
                      'Context is a budget. Put what never changes first, so that it can be cached.',
                      'Compaction replaces a long conversation by a summary. Prompts belong in version control, with tests that compare versions case by case.',
                      'Retrieval finds the documents to put into the context.',
                  ])
