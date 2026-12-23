from lib import *

blocks = [
    P('''At the end of [Functions](#code-funcs) Bit could remember, decide, repeat and use skills you had named, but each box still held
    one value. Now Bit has five parcels to deliver. With the tools so far that means five boxes, `parcel1`, `parcel2` and so on up to
    `parcel5`, and a separate line of code for each one when it is time to deliver. Now imagine a thousand parcels.'''),
    P('''The problem is that Bit has **many things of the same kind**, and the program needs to handle them as a group. The tool for
    that is a **list**: one box that holds many values in order. JavaScript calls it an **array**.'''),

    H2('Lists: many values, one name', 'why'),
    CALLOUT('why', 'Why lists exist', '''Real data comes in collections: the files in a folder, the devices on your Wi-Fi, the packets in a capture,
    the lines in a log file, the messages in an inbox, the squares on Bit’s route. A list gives the whole collection one name, so you can deal
    with it as a unit. You can ask how many items there are or which one is third, or go through every one.''',
    '''Put a list and a loop together and the **same few lines of code handle ten items or ten million**. That combination is probably the
    most used pattern in all of programming.'''),

    H2('Indexes: a shelf of boxes', 'shelf'),
    P('''Picture a shelf with numbered slots. A list is a row of boxes, and each box has a **position number**, called its **index**.
    To read one item, write the list’s name followed by the index in square brackets. As in [Loops](#code-loops), counting starts at
    **zero**, so the first item is at index 0. The stepper draws the numbers above the slots so that you can see them.'''),
    STEP('Reading items by position',
         '''
         route = ["north", "east", "east"]
         first = route[0]
         last = route[2]
         print(first)
         print(len(route))
         ''',
         '''
         const route = ["north", "east", "east"];
         const first = route[0];
         const last = route[2];
         console.log(first);
         console.log(route.length);
         ''',
         {1: 'One box, three items, each with a position number above it. The first is 0, not 1.',
          2: 'Index 0 is the first item: the text {first}.', 3: 'Index 2 is the **last** of three items, because 0, 1, 2. The index of the last item is always the length minus one.',
          4: 'Show the first stop.', 5: 'How many items? Python `len(route)`; JavaScript `route.length`.'}),
    CALLOUT('gotcha', 'Counting from zero, and off the end', '''A list of 3 items has indexes 0, 1 and 2. Asking for index 3 is an error in Python (**IndexError**) and quietly gives `undefined` in JavaScript, which is worse because the problem shows up later.
    This "one too far" mistake is the most common bug in the whole subject, which is why [Errors and Debugging](#code-debug) has a name for it (the off-by-one error). Python also lets you count **from the end**: `route[-1]` is the last item.'''),

    H2('Changing a list', 'change'),
    P('''Unlike the numbers and text you have used so far, a list can be **changed in place**. You can add an item to the end, take one
    off the end or replace one item, and the box still holds the same list. The Memory panel flashes each time the list changes.'''),
    STEP('Adding, replacing and removing',
         '''
         stops = ["depot", "cafe"]
         stops.append("park")
         stops[0] = "garage"
         last = stops.pop()
         print(len(stops))
         ''',
         '''
         const stops = ["depot", "cafe"];
         stops.push("park");
         stops[0] = "garage";
         const last = stops.pop();
         console.log(stops.length);
         ''',
         {1: 'Two stops.', 2: 'Add `"park"` to the end (Python `append`, JavaScript `push`). The list grows to three.',
          3: 'Put a new value in slot 0. The old one, `"depot"`, is gone.', 4: 'Remove the **last** item and hand it back, so it can be stored in `last`. The list is back to two.',
          5: 'Two items are left: the garage and the cafe.'}),
    P('''The table collects these operations together with two more: checking whether a value is in the list, and writing an empty list.'''),
    TABLE(['You want to', 'Python', 'JavaScript'], [
        ['read item i', '`xs[i]`', '`xs[i]`'],
        ['replace item i', '`xs[i] = value`', '`xs[i] = value`'],
        ['count the items', '`len(xs)`', '`xs.length`'],
        ['add to the end', '`xs.append(v)`', '`xs.push(v)`'],
        ['remove and return the last', '`xs.pop()`', '`xs.pop()`'],
        ['is it in the list?', '`v in xs`', '`xs.includes(v)`'],
        ['an empty list', '`[]`', '`[]`'],
    ], 'The everyday list operations'),
    CALLOUT('deep', 'A `const` list can still change', '''In JavaScript, `const` means that the **box** can never be pointed at another list.
    It does not freeze the list’s contents. Pushing to a `const` array is fine; assigning a different array to it is an error.
    Python has no `const`, so the question does not arise.'''),

    H2('Looping over a list: every item in turn', 'each'),
    P('''To visit each item in turn, loop over the list itself: `for item in list` in Python and `for (const item of list)` in
    JavaScript. You need no index at all. In the next stepper the box `w` receives each weight in order.'''),
    P('''The running total is the **accumulator** from [Loops](#code-loops), a box that collects a result one round at a time.
    Here it is fed from a list.'''),
    STEP('Add up every weight',
         '''
         weights = [4, 9, 2]
         total = 0
         for w in weights:
             total += w
         print(total)
         ''',
         '''
         const weights = [4, 9, 2];
         let total = 0;
         for (const w of weights) {
           total += w;
         }
         console.log(total);
         ''',
         {1: 'Three parcel weights in one list.', 2: 'The running total.',
          3: LOOP('Take the first item: `w` is {w}.', 'The next item: `w` is {w}.', 'The list is used up, so the loop ends.', 4),
          4: 'Add `w` to the total: now {total}.', 5: 'The list is finished. Whatever its length was, the same three lines would have worked.'}),
    TRY('Find the biggest',
        '''
        weights = [4, 9, 2, 7]
        heaviest = weights[0]
        for w in weights:
            if w > heaviest:
                heaviest = w
        print("Heaviest:", heaviest)
        ''',
        '''
        const weights = [4, 9, 2, 7];
        let heaviest = weights[0];
        for (const w of weights) {
          if (w > heaviest) {
            heaviest = w;
          }
        }
        console.log("Heaviest:", heaviest);
        '''),
    P('''That program puts loops, decisions and boxes to work together. It starts with the first item as the champion and replaces it
    whenever a bigger one turns up. Try other weights, then an empty list. What goes wrong, and why?'''),

    H2('Filtering: a new list from the items that pass', 'filter'),
    P('''A very common job is to build a **new** list from the items that pass a test. Start with an empty list, go through the
    original and `append` the ones you want. It is the accumulator again, with a list collecting the results instead of a number.'''),
    STEP('Keep only the heavy parcels',
         '''
         weights = [4, 9, 2, 7]
         heavy = []
         for w in weights:
             if w > 5:
                 heavy.append(w)
         print(len(heavy))
         ''',
         '''
         const weights = [4, 9, 2, 7];
         const heavy = [];
         for (const w of weights) {
           if (w > 5) {
             heavy.push(w);
           }
         }
         console.log(heavy.length);
         ''',
         {1: 'The original list, which never changes.', 2: 'An empty list to collect the heavy ones.',
          3: LOOP('First item: {w}.', 'Next item: {w}.', 'No more items.', 4),
          4: 'Is {w} above 5?', 5: 'Yes, so it joins the new list. Watch the new list grow.', 6: 'Two items passed the test.'}),

    H2('Aliases and copies: two names, one list', 'alias'),
    P('''Here is the surprise that catches nearly everyone. Suppose `a` holds a number and you write `b = a`. A number cannot be
    changed in place, so the only way to change `a` is to give it a new value, as in `a = a + 1`. That puts a new number in `a`,
    and `b` keeps the old one.'''),
    P('''A list can be changed in place, and that makes the difference. When `a` holds a **list**, `b = a` does not copy it. It puts
    a second label on **the same list**: two labels on one shelf. Change the list through either name and both names see the change.
    The stepper marks this with *"same object as ..."*.'''),
    STEP('Two labels, one shelf',
         '''
         a = [1, 2, 3]
         b = a
         b.append(4)
         print(len(a))
         ''',
         '''
         const a = [1, 2, 3];
         const b = a;
         b.push(4);
         console.log(a.length);
         ''',
         {1: 'A list with three numbers.', 2: 'This does **not** copy the list. It puts a second label on the same one: Memory says so.',
          3: 'We add to the list through `b`...', 4: '...and `a` has four items. There is only one list, and both names point at it.'}),
    P('''If you want an independent copy, ask for one: `list(a)` or `a.copy()` in Python, `[...a]` in JavaScript. The two lists then
    go their separate ways.'''),
    STEP('Making a real copy',
         '''
         a = [1, 2, 3]
         c = list(a)
         c.append(4)
         print(len(a))
         ''',
         '''
         const a = [1, 2, 3];
         const c = [...a];
         c.push(4);
         console.log(a.length);
         ''',
         {2: 'A **copy**: a new list with the same items. Memory no longer says "same object".', 3: 'Only the copy grows.', 4: '`a` is untouched, with its three items.'}),
    CALLOUT('why', 'Why lists are shared', '''Copying a large list every time you pass it to a function or put it in another box would be slow,
    so languages hand out a second label instead. That is fast and usually what you want. It also means that a function that changes its
    list parameter changes the caller’s list too. Whenever a list changes and you did not expect it, remember "same object as".'''),

    H2('Nested lists: lists of lists', 'nested'),
    P('''A list can hold anything, including other lists. Bit’s own map is built that way: a list of rows, where each row is a list of
    squares. A row can also be a string, because you can index a string the same way. To get one square you index twice, row first
    and then column.'''),
    STEP('A map in code',
         '''
         rows = ["#.#", "..G"]
         row = rows[1]
         cell = row[2]
         print(cell)
         ''',
         '''
         const rows = ["#.#", "..G"];
         const row = rows[1];
         const cell = row[2];
         console.log(cell);
         ''',
         {1: 'Two rows of three squares: wall, floor, wall, then floor, floor, goal.', 2: 'The row at index 1: the second row.', 3: 'The square at index 2 in that row: the third one, the goal pad.', 4: 'You can combine the last three steps as `rows[1][2]`.'}),

    H2('Bit follows a list', 'bit'),
    P('''The most interesting use of a list is as **data that drives the program**. Until now each program was the series of moves
    itself. Now you write a short program that reads a list of moves, and the list is the part that changes from one route to the next.
    Each mission below gives you a list. Your job is the loop that makes sense of it.'''),
    BITGRID('code-6-route', 'Mission 1: follow the route',
            'The list `route` holds one letter per instruction: `"F"` means forward one square, `"R"` turn right, `"L"` turn left. Write a loop that goes through the list and does what each letter says.',
            '''
            ######
            #>..##
            ###.##
            ###.G#
            ######
            ''', {'at': 'G'},
            'route = ["F", "F", "R", "F", "F", "L", "F"]\n\n# go through the list and act out each letter\n',
            'const route = ["F", "F", "R", "F", "F", "L", "F"];\n\n// go through the list and act out each letter\n',
            'route = ["F", "F", "R", "F", "F", "L", "F"]\n\nfor step in route:\n    if step == "F":\n        move()\n    elif step == "R":\n        turn_right()\n    else:\n        turn_left()',
            'const route = ["F", "F", "R", "F", "F", "L", "F"];\n\nfor (const step of route) {\n  if (step === "F") {\n    move();\n  } else if (step === "R") {\n    turnRight();\n  } else {\n    turnLeft();\n  }\n}',
            hint='A loop over `route`, and inside it an `if` / `elif` / `else` on the letter: `if step == "F": move()`, and so on.', tools=['move', 'turn']),
    BITGRID('code-6-legs', 'Mission 2: a list of legs',
            'The list `legs` gives the length of each straight section of a spiral. Walk each leg, then turn right before the next. You will need a loop inside a loop: one for the list, one to move that many squares.',
            '''
            ######
            #>...#
            ####.#
            ###G.#
            ######
            ''', {'at': 'G'},
            'legs = [3, 2, 1]\n\n# for each length in the list: move that many squares, then turn right\n',
            'const legs = [3, 2, 1];\n\n// for each length in the list: move that many squares, then turn right\n',
            'legs = [3, 2, 1]\n\nfor n in legs:\n    for i in range(n):\n        move()\n    turn_right()',
            'const legs = [3, 2, 1];\n\nfor (const n of legs) {\n  for (let i = 0; i < n; i++) {\n    move();\n  }\n  turnRight();\n}',
            hint='The outer loop takes each `n` from the list. The inner loop does `move()` n times. After the inner loop, `turn_right()`.', tools=['move', 'turn']),
    BITGRID('code-6-roll-call', 'Mission 3: roll call',
            'Make Bit say every name in the list, one at a time: `Bit`, `Pip` and `Dot`.',
            '''
            ####
            #>.#
            ####
            ''', {'says': ['Bit', 'Pip', 'Dot']},
            'names = ["Bit", "Pip", "Dot"]\n\n# say each name\n',
            'const names = ["Bit", "Pip", "Dot"];\n\n// say each name\n',
            'names = ["Bit", "Pip", "Dot"]\n\nfor name in names:\n    say(name)',
            'const names = ["Bit", "Pip", "Dot"];\n\nfor (const name of names) {\n  say(name);\n}',
            hint='A `for` loop over `names`, and `say(name)` in the block.', tools=['say']),

    H2('Common mistakes', 'mistakes'),
    P('''Count from zero. The index of the last item is the length minus one, and one step further runs off the end of the list.
    The box on counting from zero, in the section on indexes, shows what each language does then.'''),
    P('''Remember that `b = a` shares a list instead of copying it. If a list changes although no line seemed to touch it, check
    whether another name points at the same list. Ask for a copy with `list(a)`, `a.copy()` or `[...a]` when you need one.'''),
    P('''Keep the two languages’ spellings apart. Python uses `xs.append(v)` and `len(xs)`; JavaScript uses `xs.push(v)` and
    `xs.length`. Borrow a word from the other language and you get an error: `push` or `.length` in Python gives an
    **AttributeError**, `append` in JavaScript a **TypeError** and `len` a **ReferenceError**. The table of everyday list
    operations shows both spellings side by side.'''),

    H2('Practice', 'practice'),
    EX('code-6-ex-total', 'Total weight', 'py',
       'Write a function `total(numbers)` that returns the sum of a list of numbers using a loop (do not use the built-in `sum`). An empty list should give 0.',
       'def total(numbers):\n    result = 0\n    for n in numbers:\n        result += n\n    return result',
       hints=['Start a box at 0 and add each number to it. Return it after the loop.'],
       why='This is the accumulator pattern wrapped in a function. Starting at 0 is why the empty list works without any special case.',
       starter='def total(numbers):\n    ...\n',
       check='assert total([4, 9, 2]) == 15, "total([4, 9, 2]) should be 15"\nassert total([]) == 0, "an empty list totals 0"\nassert total([-1, 1]) == 0, "negative numbers too"\nassert total([5]) == 5, "a list of one"'),
    EX('code-6-ex-longest', 'Longest word', 'py',
       'Write `longest(words)` that returns the longest word in a non-empty list of words. If two are equally long, return the first. (Use `len(word)`.)',
       'def longest(words):\n    best = words[0]\n    for word in words:\n        if len(word) > len(best):\n            best = word\n    return best',
       hints=['Like finding the biggest number: start with the first word as the champion and replace it when a longer one turns up.'],
       why='The "champion so far" pattern works for anything you can compare: the biggest, smallest, longest, newest. Using `>` rather than `>=` is what keeps the *first* of two equal words.',
       starter='def longest(words):\n    ...\n',
       check='assert longest(["bit", "pip", "robot"]) == "robot", "robot is the longest"\nassert longest(["ab", "cd"]) == "ab", "ties go to the first"\nassert longest(["x"]) == "x", "a list of one"'),
    EX('code-6-ex-evens', 'Keep the even numbers', 'js',
       'Write `evens(numbers)` that returns a **new** array containing only the even numbers from the array it is given, in the same order. Do not change the original array.',
       'function evens(numbers) {\n  const result = [];\n  for (const n of numbers) {\n    if (n % 2 === 0) {\n      result.push(n);\n    }\n  }\n  return result;\n}',
       hints=['The filter pattern: start with an empty array, loop, test, `push`.'],
       why='Building a new list and returning it leaves the original unchanged, so the caller can keep using it. Changing the argument in place would surprise whoever passed it in (the shared-list lesson).',
       starter='function evens(numbers) {\n  // return a new array\n}\n',
       check='assert(typeof evens === "function", "Define a function named evens.");\nconst input = [1, 2, 3, 4, 6, 7];\nconst r = evens(input);\nassert(JSON.stringify(r) === "[2,4,6]", "evens([1, 2, 3, 4, 6, 7]) should be [2, 4, 6]. Got " + JSON.stringify(r));\nassert(JSON.stringify(input) === "[1,2,3,4,6,7]", "Do not change the original array.");\nassert(JSON.stringify(evens([])) === "[]", "An empty array gives an empty array.");'),
    EX('code-6-ex-alias', 'Who changed my list?', 'think',
       ['Predict what this prints, then check by stepping it:',
        {'t': 'code', 'lang': 'text', 'attrs': {}, 'code': 'a = [1, 2, 3]\nb = a\nc = list(a)\nb.append(4)\nc.append(5)\nprint(len(a), len(b), len(c))', 'line': 1},
        'Which names point at the same list?'],
       '4 4 4. `a` and `b` are the same list, so adding 4 through `b` makes both four items long. `c` is a copy, which started with three items, and adding 5 made it four. (The lengths are all 4 by coincidence; the *contents* differ: a and b hold [1, 2, 3, 4] and c holds [1, 2, 3, 5].)',
       hints=['Draw three labels and two shelves.'],
       why='Aliasing is the thing to check when "a value changed and nothing touched it". Printing the list itself, not just its length, would have shown the difference at once.'),
    CHECK('code-6-ch-checkpoint', 'Lists checkpoint',
          Q('A list has 5 items. What is the index of the last one?',
            [('4', True), ('5', False), ('1', False), ('0', False)],
            'Indexes run from 0, so five items have indexes 0, 1, 2, 3, 4. The last index is always the length minus one.'),
          Q('After `b = a` where `a` is a list, what happens when you append to `b`?',
            [('`a` changes too, because both names point at the same list', True), ('Only `b` changes', False), ('An error: lists cannot be assigned', False), ('Nothing happens until you print them', False)],
            'Assigning a list does not copy it. If you need a separate list, ask for a copy explicitly.'),
          Q('What is the main benefit of putting items in a list instead of in separate boxes?',
            [('The same loop handles any number of them', True), ('It uses less memory', False), ('Lists are always sorted', False), ('You do not need names', False)],
            'A list lets code work on a collection of any size with the same few lines.'),
          Q('You want a new list that contains only the items that pass a test. Which pattern fits?',
            [('Start with an empty list, loop over the original, append the ones that pass', True), ('Loop over the original and delete the ones that fail', False), ('Make a copy and sort it', False), ('Use a while loop that never ends', False)],
            'Building a new list from the items you want leaves the original alone, which is almost always safer than editing it while you read it.')),

    H2('Key terms and what comes next', 'next'),
    P('''You have met lists before in the shell, where a list of words is what `for f in *.log` loops over
    ([Shell Scripting](#scripting)). They carry on in the Python chapters, with slicing, comprehensions and sorting in
    [Python Data Structures](#py-data), and in JavaScript, with `map`, `filter` and `reduce` in
    [JavaScript Fundamentals](#js-basics/arrays).'''),
    P('''A list finds things by **position**, and often that is not what you have. You know the name of a thing and you want its
    details: the weight of the parcel labelled `A`, or the address that goes with a name. That calls for a **look-up table**,
    the subject of [Dictionaries](#code-dicts).'''),
]

terms = [
    ('list', 'an ordered collection of values in one box; called an array in JavaScript'),
    ('array', 'JavaScript’s word for a list'),
    ('index', 'the position number of an item in a list, counting from zero'),
    ('element', 'one item in a list'),
    ('append / push', 'add an item to the end of a list (Python / JavaScript)'),
    ('length', 'how many items a list has; len(xs) in Python, xs.length in JavaScript'),
    ('iterate', 'to go through the items of a collection one at a time'),
    ('filter', 'build a new list from the items that pass a test'),
    ('alias', 'a second name that refers to the same list instead of a copy'),
    ('copy', 'a new, independent list with the same items'),
    ('nested list', 'a list that contains other lists'),
]

CHAPTER = chapter('code-lists', 'Lists',
                  'Collections in code: indexes, adding and removing, going through every item, building new lists, why two names can share one list, and a robot driven by a list',
                  'code-funcs', 107,
                  ['Make a list and read its items by position',
                   'Add, replace, remove and count items',
                   'Go through a list with a loop to total, search and filter',
                   'Explain why two names can refer to the same list, and make a real copy',
                   'Drive a program from a list of instructions'],
                  blocks, terms, level='basics', part='code', file='11.06-code-lists.gm')

CHAPTER['needs'] = ['code-loops', 'code-funcs']
CHAPTER['summary'] = [
    'A list keeps many values of the same kind in order under one name, and an index that counts from zero picks out one of them.',
    'You can add, replace and remove items in place, and a loop over the list visits every item without an index.',
    'The accumulator and filter patterns total, search and build new lists with the same few lines, whatever the length of the list.',
    'Assigning a list to a second name shares it instead of copying it, so ask for a copy when you need an independent list.',
    'A list of instructions can drive a program, so that the data changes instead of the code.',
]
