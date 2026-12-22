from more import *

blocks = [
    P('You changed a sentence in the prompt. You try three questions, the answers look better, and you ship it. On Monday the support team reports that the assistant now apologises in every message and gets dates wrong. Nobody had tried a date. This chapter replaces “looks better” by a number, and then spends some time on how that number can mislead you.'),
    H2('What does good mean?', 'define'),
    P('Before you can measure, you have to say what counts as success, in a way two people would judge alike. “Helpful” is not a criterion. “Names the correct office and its opening hours” is one. If you and a colleague grade ten answers separately and disagree on four, rewrite the criterion before you write any code.'),
    TABLE(['Kind of check', 'Works for', 'Example'], [
        ['Exact comparison', 'labels, numbers, names', '`answer == "00:15"`'],
        ['A program that tests the result', 'code, queries, files', 'run the tests, execute the SQL and compare the rows'],
        ['A rule', 'form, forbidden content', 'at most 80 words, valid JSON, contains no price'],
        ['A model as judge', 'free text with clear criteria', '“Does the reply name a date for the visit? yes/no”'],
        ['A person', 'taste, risk, everything new', 'read twenty answers every week'],
    ]),
    P('Use the first kind that works. For agents, judge the **result** and not the path: is the ticket closed, does the file exist, do the tests pass? There are many good ways to get there, and a test that demands particular steps punishes the clever ones.'),
    H2('A test set that resembles life', 'dataset'),
    P('Collect real inputs. Then add what real users will do and you would rather not think about: an empty message, a question in another language, two questions at once, a request that must be refused, a question whose answer is “I don’t know”. Thirty good cases beat three hundred invented ones that all sound like you.'),
    P('Split the cases in two. Tune your prompt on the first part. Look at the second part only before a release. If you use every case for tuning, you will end up with a prompt that is very good at those cases.'),
    H2('How much is 83%?', 'noise'),
    P('Your assistant passes 25 of 30 cases. After a change it passes 27. Is it better? The [statistics chapter](#stats) had the tool for this: an interval.'),
    RUN('''
    from math import sqrt

    def wilson(passed, n, z=1.96):
        p = passed / n
        middle = (p + z*z / (2*n)) / (1 + z*z / n)
        half = z * sqrt(p*(1-p)/n + z*z / (4*n*n)) / (1 + z*z / n)
        return middle - half, middle + half

    for name, passed, n in [("before", 25, 30), ("after", 27, 30), ("before, ten times as many", 250, 300), ("after, ten times as many", 270, 300)]:
        low, high = wilson(passed, n)
        print(f"{name:27} {passed / n:.0%}   between {low:.0%} and {high:.0%}")
    '''),
    P('With thirty cases the two ranges overlap almost completely. You have learned nothing yet. The lab shows the same with many repetitions. Set the real difference to 7 points and look how often a test with 40 trials notices.'),
    WIDGET('statsim', mode='ab', title='How many cases do you need?', about='A is your old prompt, B the new one. Find the number of trials at which a real improvement of 5 points is noticed eight times out of ten.', base=0.8, lift=0.07, n=40),
    H3('Compare case by case'),
    P('There is a way to get more out of the same thirty cases. Both versions answered the **same** questions, so look only at those where they differ. If the change did nothing, a difference is as likely to go one way as the other, like a coin.'),
    RUN('''
    from math import comb

    def sign_test(only_new, only_old):
        """Chance of a split at least this uneven if both versions are equally good."""
        n, k = only_new + only_old, max(only_new, only_old)
        return min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n)

    print("new wins 3, old wins 1: ", f"{sign_test(3, 1):.2f}")
    print("new wins 9, old wins 1: ", f"{sign_test(9, 1):.3f}")
    print("new wins 40, old wins 31:", f"{sign_test(40, 31):.2f}")
    '''),
    P('Nine against one is convincing. Forty against thirty-one is not, although forty sounds like a lot. And whatever the test says, read the cases that got worse. One of them may be the one that matters.'),
    H2('Ask more than once', 'repeat'),
    P('The same question can get a right answer today and a wrong one tomorrow. Run every case several times. Then you can ask two different questions: how often is it right on average, and how often is it right **every time**? For something that runs unattended, only the second counts.'),
    RUN('''
    for p in [0.99, 0.95, 0.90, 0.80]:
        print(f"right {p:.0%} of the time: all of 10 runs right {p ** 10:4.0%}, at least one of 3 right {1 - (1 - p) ** 3:.1%}")
    '''),
    P('An agent with ten steps, each 95% reliable, finishes without a mistake six times out of ten. That is why checking and correcting along the way is worth more than a slightly better model.'),
    H2('A model as judge', 'judge'),
    P('For free text you can let another model grade. It is fast and never tired, and it has habits: it likes long answers, it likes the first of two, it likes text that sounds like its own. Treat it as a new employee. Before you trust it, let it grade fifty answers that you have graded yourself, and compare.'),
    RUN('''
    # person says, judge says -> how many of 100 answers
    counts = {("good", "good"): 78, ("good", "bad"): 4, ("bad", "good"): 11, ("bad", "bad"): 7}
    n = sum(counts.values())
    agree = (counts["good", "good"] + counts["bad", "bad"]) / n

    person_good = (counts["good", "good"] + counts["good", "bad"]) / n
    judge_good = (counts["good", "good"] + counts["bad", "good"]) / n
    chance = person_good * judge_good + (1 - person_good) * (1 - judge_good)
    print(f"they agree on {agree:.0%}")
    print(f"they would agree on {chance:.0%} by chance, so kappa is {(agree - chance) / (1 - chance):.2f}")
    print(f"of the bad answers, the judge finds {counts['bad', 'bad'] / 18:.0%}")
    '''),
    P('Eighty-five percent agreement sounds excellent. Most answers are good, though, so a judge that says “good” every time would reach 82%. **Cohen’s kappa** subtracts the agreement you get by chance: 0 is chance, 1 is perfect, and 0.40 is not good enough. The last line says it plainly: this judge misses six out of ten bad answers.'),
    TABLE(['Help the judge', 'How'], [
        ['One question at a time', '“Is the date correct?” instead of “Rate the quality from 1 to 10”'],
        ['Give it the facts', 'the correct answer, the policy, the source text'],
        ['Reasons first, verdict last', 'let it quote the sentence it relies on before it decides'],
        ['Swap the order', 'when comparing two answers, ask twice, once each way round, and count only agreements'],
        ['Hide the author', 'never say which answer comes from the new version'],
    ]),
    H2('More than right or wrong', 'cost'),
    P('A version that is right 2% more often and costs five times as much may be a bad trade. Record the time, the tokens and the price with every run, and divide by the number of tasks **solved**, not attempted. A cheap model that needs three attempts and a person to clean up afterwards is not cheap.'),
    EX('aiev-ex-cost', 'Cost per solved task', 'py',
       'Each run is a dictionary with `task`, `ok` and `cost`. A task may have several runs, because failed ones were repeated. Write `cost_per_solved(runs)`: the total cost of all runs, failures included, divided by the number of tasks with at least one success. Return `None` if nothing was solved.',
       '''
       def cost_per_solved(runs):
           solved = {r["task"] for r in runs if r["ok"]}
           if not solved:
               return None
           return sum(r["cost"] for r in runs) / len(solved)
       ''',
       hints=['Failed runs cost money too.', 'Count each solved task once, however often it was solved.'],
       starter='def cost_per_solved(runs):\n    return sum(r["cost"] for r in runs) / len(runs)',
       check='r = [{"task": 1, "ok": False, "cost": 2}, {"task": 1, "ok": True, "cost": 2}, {"task": 2, "ok": True, "cost": 1}, {"task": 3, "ok": False, "cost": 5}]\nassert cost_per_solved(r) == 5.0\nassert cost_per_solved(r[:1]) is None\nassert cost_per_solved([]) is None',
       why='A cheap model that needs four attempts can be more expensive than a good one that needs one. That becomes visible only if the failures are paid for by the successes.'),
    H2('How test results go bad', 'pitfalls'),
    UL('**The answers leaked.** Public benchmarks are on the web, and the web is training data. A high score on a famous test may be memory. Your own cases, never published, are worth more.',
       '**The test became the goal.** After fifty rounds of tuning on the same thirty cases the score measures your patience. Replace some cases every month with new ones from real use.',
       '**The environment helped.** An agent found last week’s solution in the version history, or changed the test instead of the code. Read complete transcripts of a few runs, successful ones included.',
       '**The grader was wrong.** When a score looks too good or too bad, suspect the grader first. An exact comparison may reject “00:15 Uhr” or accept an empty answer.',
       '**The world moved.** A question about “the current price” had the right answer in spring.'),
    H2('Watch it in real use', 'production'),
    P('Tests before release tell you what you thought of. Real use tells you the rest. Record each request with its version, look at a random sample every week, and make it easy for users to say “this was wrong”. Every such report becomes a new test case. After a year, this collection is the most valuable part of the system. Models can be bought.'),
    H2('Practice', 'practice'),
    CHECK('aiev-check', 'Check your understanding',
          Q('Version A passes 25 of 30 cases and version B 27 of 30. What do you conclude?', [('Not much, the difference is within the noise', True), ('B is better', False)], 'Compare the cases on which they differ, or use more cases.'),
          Q('A judge model agrees with you on 90% of the answers. 90% of all answers are good. How good is the judge?', [('Possibly no better than always saying “good”', True), ('Very good', False)], 'Look at kappa, or at how many of the bad answers it finds.'),
          Q('An agent’s test demands that it calls the search tool first. It solves the task without searching. What is wrong?', [('The test, because it checks the path and not the result', True), ('The agent', False)], 'Judge outcomes, unless a step is required for safety.'),
          Q('Each step of a ten-step task succeeds 95% of the time. How often does the whole task succeed?', [('About 60%', True), ('95%', False), ('About 85%', False)], '0.95 to the power of 10 is 0.60.')),
    PROJECT('aiev-project', 'Your first honest evaluation', 'intermediate', 90, ['evaluation', 'statistics', 'writing criteria'],
            H3('Thirty cases'), P('Take a task you really use a model for. Write thirty inputs with a one-line criterion each. Ask somebody else to grade ten answers by your criteria, and repair the criteria where you disagree.'),
            H3('Two versions, three runs each'), P('Run both versions three times on every case. Report the pass rate with an interval, the share of cases that pass all three runs, and the sign test on the cases that differ.'),
            H3('Read the failures'), P('Sort the failures into kinds. Fix the most common kind. Do not touch anything else, and measure again.')),
    H2('See it for real: a small evaluation with Inspect', 'real'),
    P('Inspect is an open-source framework from the UK AI Security Institute. An evaluation is a data set, a solver that produces answers, and a scorer. This one asks three questions five times each.'),
    FILE('times.py', '''
    # python3 -m pip install inspect-ai
    from inspect_ai import Task, task
    from inspect_ai.dataset import Sample
    from inspect_ai.scorer import match
    from inspect_ai.solver import generate, system_message


    @task
    def end_times():
        return Task(
            dataset=[
                Sample(input="A backup starts at 23:50 and takes 25 minutes. When does it end?", target="00:15"),
                Sample(input="A shift starts at 06:30 and lasts 8 hours. When does it end?", target="14:30"),
                Sample(input="A call starts at 09:59 and lasts 2 minutes. When does it end?", target="10:01"),
            ],
            solver=[system_message("Answer with the time only, as HH:MM."), generate()],
            scorer=match(),
            epochs=5,
        )
    '''),
    SH('''
    inspect eval times.py --model mockllm/model        # no model needed: checks that the pipeline works
    inspect eval times.py --model ollama/qwen3:4b      # a local model
    inspect view                                       # read every answer in the browser
    '''),
    P('The first command runs with a stand-in that always gives the same silly answer, so the accuracy must be 0. Test your test this way before you spend money on it. The [Inspect documentation](https://inspect.aisi.org.uk/) has many ready-made evaluations. Anthropic’s article on [evaluations for agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) is a good second read.'),
    H2('Glossary and next steps', 'glossary-and-next-steps'),
    P('Next: [Attacking and Defending AI](#ai-security). So far your users meant well.'),
]

CHAPTER = chapter('ai-evals', 'Evaluating AI: Is It Good, Is It Better?',
                  'Turn “looks better” into a number, and know how far to trust that number.', 'ai-systems', 95,
                  ['Write a criterion two people apply alike', 'Compare two versions with an interval and a paired test', 'Calibrate a model used as judge', 'Report reliability and cost per solved task'],
                  blocks, [('evaluation', 'a repeatable test of a system on a fixed set of cases'),
                           ('held-out set', 'cases that are not used while tuning'),
                           ('paired comparison', 'comparing two versions on the same cases, case by case'),
                           ('Cohen’s kappa', 'agreement between two graders after subtracting agreement by chance'),
                           ('contamination', 'test answers that were part of the training data'),
                           ('pass@k / pass^k', 'the chance that at least one, or that every one, of k runs succeeds')],
                  part='ai', file='40b-041-evals.gm')
