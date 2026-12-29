from more import *

_MACHINE = '''LOAD, STORE, SET, ADD, SUB, JUMP, JNZ, HALT = range(8)

def run(program, memory):
    memory = program + [0] * (200 - len(program)) + memory + [0] * (56 - len(memory))
    r, pc = [0, 0, 0, 0], 0
    for _ in range(20000):
        op, x, y = memory[pc:pc + 3]
        pc += 3
        if op == LOAD:    r[x] = memory[y]
        elif op == STORE: memory[y] = r[x]
        elif op == SET:   r[x] = y
        elif op == ADD:   r[x] = (r[x] + r[y]) & 255
        elif op == SUB:   r[x] = (r[x] - r[y]) & 255
        elif op == JUMP:  pc = y
        elif op == JNZ:   pc = y if r[x] else pc
        elif op == HALT:  return memory[200:]
    raise RuntimeError("20,000 steps and no HALT")

'''

blocks = [
    P('[Codes](#codes) showed how bits are written so that they take less space, or so that damage can be noticed. Those bits still have to be stored and added by switches. [How Computers Work](#computers) treated the processor as a box that follows instructions. Now you open the box. You start with a single switch, turn switches into gates, gates into an adder, an adder into a processor, and end with a small computer that you program yourself. After that comes the part that explains why some programs are a hundred times faster than others that do the same work: the long road between the processor and its data.'),
    P('Nothing here needs mathematics beyond adding. Every step is a lab you can touch, and each one is made only of parts from the step before.'),
    H2('Transistors and logic gates: one switch', 'switch'),
    P('A **transistor** is a switch without moving parts. A voltage on one wire, the gate, decides whether current may flow between two others. A modern phone chip contains around twenty billion of them, each a few dozen atoms wide in its smallest dimension, and each can switch billions of times a second. A transistor held part-open [amplifies](#circuits/active) instead.'),
    P('There are two kinds, and the trick is to use them as a pair: one conducts when its gate is high, the other when it is low. Join them and you get an output that is always connected to exactly one side, high or low, never to both. That is why a chip that is doing nothing uses almost no power.'),
    P('Wire a few transistors together and you get a **logic gate**, a small circuit that takes one or two inputs and answers with 0 or 1. Pick a gate, flip its inputs and see what it answers. NAND is AND with the answer turned round. Remember it, because in the next lab you build AND, OR and XOR from it alone. On the web page, the Adders tab looks ahead to the next section.'),
    WIDGET('gates'),
    LAB('transistor', 'Toggle the input of the inverter and watch which switch conducts. Then build AND, OR and XOR using only NAND gates.'),
    RUN('''
    def nand(a, b):
        return 0 if a and b else 1

    # everything else is NAND, wired differently
    def inv(a):      return nand(a, a)
    def and_(a, b):  return inv(nand(a, b))
    def or_(a, b):   return nand(inv(a), inv(b))
    def xor(a, b):
        middle = nand(a, b)
        return nand(nand(a, middle), nand(b, middle))

    print("a b | and or xor")
    for a in (0, 1):
        for b in (0, 1):
            print(a, b, "| ", and_(a, b), "", or_(a, b), "", xor(a, b))
    '''),
    P('One kind of part is enough for every calculation there is. That is worth a pause. The rest of this chapter only arranges copies of `nand`.'),
    H2('Adding with gates', 'adding'),
    P('Add two binary digits by hand. 0+0 is 0, 0+1 is 1, and 1+1 is 0 with a **carry** of 1 into the next column. The sum digit is the XOR of the two, and the carry is their AND. A **full adder** also takes the carry from the column on its right. Put eight in a row and you can add bytes.'),
    LAB('adder', 'Add two numbers and follow the carry. Then find the pair of numbers for which it has to run through all eight columns.'),
    EX('mach-ex-adder', 'Build an eight-bit adder', 'py',
       'Write `add8(a, b)` for two numbers from 0 to 255. Work bit by bit from the right with `&`, `|` and `^` only, no `+` between numbers. Return `(total, carry)`: the lowest eight bits of the result, and the carry out of the last column.',
       '''
       def full_adder(a, b, carry):
           return a ^ b ^ carry, (a & b) | (carry & (a ^ b))

       def add8(a, b):
           total = carry = 0
           for i in range(8):
               bit, carry = full_adder((a >> i) & 1, (b >> i) & 1, carry)
               total |= bit << i
           return total, carry
       ''',
       hints=['`(a >> i) & 1` is bit number i.', 'The carry of a column is 1 if at least two of its three inputs are 1.', 'Put the sum bit back in place with `total |= bit << i`.'],
       starter='def full_adder(a, b, carry):\n    return a ^ b, a & b\n\ndef add8(a, b):\n    total = carry = 0\n    for i in range(8):\n        bit, carry = full_adder((a >> i) & 1, (b >> i) & 1, carry)\n        total |= bit << i\n    return total, carry',
       check='for a in range(0, 256, 5):\n    for b in range(256):\n        assert add8(a, b) == ((a + b) & 255, (a + b) >> 8), (a, b, add8(a, b))\nassert add8(255, 1) == (0, 1)',
       why='Eight copies of one small circuit, each handing its carry to the next, are an adder. The carry that falls out at the left is what a processor calls the carry flag, and it is how longer numbers are added in several steps.'),
    P('Subtracting needs no new circuit. Flip all bits of the second number and start with a carry of 1: that is [two’s complement](#computers/negative-numbers-two-s-complement), and it is why hardware likes it.'),
    LAB('alu', 'All results are computed at the same time and a selector lets one through. Subtract two equal numbers and look at the Z flag: the processor sets it when the result is zero. Every `if` in every program ends at such a flag.'),
    H2('Remembering one bit', 'remember'),
    P('Everything so far forgets. Take the input away and the output is gone. To remember, a circuit has to listen to itself. Connect two gates in a ring so that each holds the other in place, and the ring keeps its state. That is a **latch**. A **flip-flop** adds a clock: it looks at its input only at the instant when the clock ticks, so that thousands of them change together and nobody reads a half-finished result. [Circuits](#circuits/clock) shows where the tick comes from.'),
    LAB('latch', 'Set it, let go, and see that it remembers. Then change the input of the flip-flop between two clock edges. Nothing happens until the tick.'),
    P('A row of 64 flip-flops is a **register**, and a processor core has a few dozen that programs can use directly. They are the only place where it can calculate. Everything else has to be brought there first.'),
    H2('A machine that follows instructions', 'cycle'),
    P('Now add a memory full of numbers and agree that some of the numbers mean “do this”. The processor does the same four steps for ever: **fetch** the instruction whose address stands in the program counter, **decode** it, **execute** it, **write back** the result. Then the counter moves on.'),
    LAB('cpucycle', 'Watch the tour once. Then step through the program yourself and predict each time where the program counter goes next.'),
    P('Here is a whole computer in thirty lines. It has 256 bytes of memory, four registers and eight instructions. Program and data live in the same memory, which is the idea all our computers share.'),
    RUN('''
    LOAD, STORE, SET, ADD, SUB, JUMP, JNZ, HALT = range(8)
    NAMES = "LOAD STORE SET ADD SUB JUMP JNZ HALT".split()

    def run(program, memory, trace=0):
        memory = program + [0] * (200 - len(program)) + memory + [0] * (56 - len(memory))
        r, pc, steps = [0, 0, 0, 0], 0, 0
        while True:
            op, x, y = memory[pc:pc + 3]                    # fetch
            pc, steps = pc + 3, steps + 1
            if op == LOAD:    r[x] = memory[y]              # decode and execute
            elif op == STORE: memory[y] = r[x]
            elif op == SET:   r[x] = y
            elif op == ADD:   r[x] = (r[x] + r[y]) & 255
            elif op == SUB:   r[x] = (r[x] - r[y]) & 255
            elif op == JUMP:  pc = y
            elif op == JNZ:   pc = y if r[x] else pc
            elif op == HALT:  return memory[200:], steps
            if steps <= trace:
                print(f"{steps:3} {NAMES[op]:5} {x} {y:3}   registers {r}")

    # multiply memory[200] by memory[201]: add the first number as often as the second says
    multiply = [LOAD, 0, 200,   LOAD, 1, 201,   SET, 2, 0,   SET, 3, 1,
                ADD, 2, 0,      SUB, 1, 3,      JNZ, 1, 12,
                STORE, 2, 202,  HALT, 0, 0]
    result, steps = run(multiply, [7, 6], trace=8)
    print("...")
    print("7 x 6 =", result[2], "after", steps, "instructions")
    '''),
    P('Look at the line `JNZ, 1, 12`: “if register 1 is not zero, continue at address 12”. A loop is nothing but a jump backwards. There is no other magic in `while` and `for`.'),
    EX('mach-ex-program', 'Write a machine program', 'py',
       'The function `run` from above is given. Write the list `largest`: a program that puts the larger of the numbers in memory 200 and 201 into memory 202. The machine has no comparison. You can count both numbers down together: whichever reaches zero last was larger. Both numbers are between 1 and 255.',
       _MACHINE + '''largest = [
    LOAD, 0, 200,  LOAD, 1, 201,  SET, 3, 1,      # addresses 0, 3, 6
    SUB, 0, 3,                                    # 9: count both down
    SUB, 1, 3,                                    # 12
    JNZ, 0, 24,                                   # 15: the first is not at zero yet
    LOAD, 2, 201,                                 # 18: the first ran out, so the second is at least as large
    JUMP, 0, 33,                                  # 21
    JNZ, 1, 9,                                    # 24: neither ran out: again
    LOAD, 2, 200,                                 # 27: only the second ran out
    JUMP, 0, 33,                                  # 30
    STORE, 2, 202,                                # 33
    HALT, 0, 0,
]
''',
       hints=['Subtract 1 from both, then test the first with JNZ, then the second.', 'If the first is zero, the second was at least as large. Load the answer again from memory, because the registers have been counted down.', 'Every instruction takes three places. Write the address of each line next to it as a comment.'],
       starter=_MACHINE + '''largest = [
    LOAD, 0, 200,       # address 0
    STORE, 0, 202,      # address 3
    HALT, 0, 0,         # address 6
]
''',
       check='for a, b in [(7, 6), (6, 7), (5, 5), (1, 255), (255, 1), (100, 99)]:\n    assert run(list(largest), [a, b])[2] == max(a, b), (a, b, run(list(largest), [a, b])[2])\nassert len(largest) < 200',
       why='With only “add”, “subtract” and “jump if not zero” you built a comparison that the machine does not have. Every `if` and every loop in every language is built from such jumps.'),
    P('What you wrote as `ADD, 2, 0` is written `add x2, x2, x0` in the language of the chip in your Mac. The program that translates one into the other is an **assembler**, and the one that translates `total += price` is a **compiler**. You can see real machine code in [What will this program load and do?](#itp-binary).'),
    H2('One bus, many devices', 'bus'),
    P('How does the processor reach the memory, the clock, the keyboard? All of them listen to the same bundle of wires. The processor puts an address on it, and exactly one device must feel spoken to.'),
    LAB('membus', 'Type an address and see which chip answers. Then find the address of a device that is not memory at all: writing a number there makes something happen.'),
    P('Slow devices would waste the processor’s time, though. There are three ways of dealing with them, and you know all three from waiting for a parcel: look out of the window every minute (**polling**), wait for the bell (an **interrupt**, a signal with which the device asks for the processor), or have a neighbour take it in and tell you when everything has arrived (**DMA**, a device copying data to memory without the processor’s help).'),
    LAB('io', 'Move a large block of data with each of the three methods and compare how much of the processor’s time is left for you.'),
    LAB('keystroke', 'All of it together, from the key under your finger to the letter on the screen. Note how long each stage takes.'),
    H2('Memory and caches: the long way to the data', 'memory'),
    P('A processor core of today can finish several instructions in a third of a nanosecond. Fetching a number from main memory takes around a hundred nanoseconds. If one instruction were a second, memory would be five minutes away and a fast SSD a day and a half. Almost everything complicated in a modern processor exists to hide that wait.'),
    LAB('memorystory', 'Fly from the memory module down to a single cell: one transistor and one tiny bucket of charge. Write a bit and watch it leak away.'),
    LAB('dram', 'Read neighbours one after the other, then jump around. The same number of reads takes three times as long.'),
    P('Memory hands out whole rows, so asking for the neighbour is cheap. The **cache** makes use of the same habit. It keeps the last few thousand pieces, each 64 or 128 bytes long, right next to the processor. If a program uses data that lie close together, it hardly ever has to wait.'),
    LAB('cpucache', 'Walk through memory in order and count the hits. Then use a stride that always lands in the same set. Then add ways and see the misses vanish.'),
    RUN('''
    from collections import OrderedDict

    def misses(addresses, line=64, lines=512):
        """A cache of 512 lines of 64 bytes that throws out the line unused for longest."""
        cache, missed = OrderedDict(), 0
        for a in addresses:
            tag = a // line
            if tag in cache:
                cache.move_to_end(tag)
            else:
                missed += 1
                cache[tag] = True
                if len(cache) > lines:
                    cache.popitem(last=False)
        return missed

    N = 600                                                # a table of 600 x 600 numbers of 8 bytes, stored row by row
    rows = (8 * (r * N + c) for r in range(N) for c in range(N))
    columns = (8 * (r * N + c) for c in range(N) for r in range(N))
    a, b = misses(rows), misses(columns)
    print(f"row by row:       {a:>7,} misses of {N * N:,}")
    print(f"column by column: {b:>7,} misses, {b / a:.0f} times as many")
    '''),
    P('Two loops, exchanged. The same additions, the same result, eight times as many trips to memory. In a compiled language you can measure this easily. In Python the difference is smaller, because its lists hold only addresses of objects scattered through memory, so it misses often either way. This is the main reason why NumPy, which stores numbers side by side, is so much faster.'),
    H2('Pipelines and branch prediction: guessing and overtaking', 'speed'),
    P('Fetching, decoding, executing and writing back need different parts of the chip. So while one instruction executes, the next can already be decoded, as on an assembly line. That works as long as no instruction needs a result that is not finished.'),
    LAB('pipeline', 'Make each instruction depend on the one before and count the gaps. Switch forwarding on. One gap remains. Which, and why?'),
    P('And what follows after an `if`? Waiting for the answer would stop the line fifteen times over. So the processor guesses, using a small note of how this branch went last time, and carries on. If the guess was wrong, it throws the work away.'),
    LAB('branchpredict', 'Feed it a loop that runs four times and ends, over and over. Compare the note with one bit and the one with two.'),
    LAB('oooexec', 'One instruction has to wait for memory. Those behind it that do not need its result overtake it. See that they still finish in order.'),
    P('Guessing is so successful, over 95% in ordinary programs, that nobody would give it up. It also opened a hole that nobody saw for twenty years. That story is told in [Memory Safety](#sec-memory/spectre).'),
    H2('SSDs: storage that wears out', 'ssd'),
    P('Memory forgets when the power goes. An SSD does not: it traps electrons in tiny insulated islands. They can be written page by page and erased only in large blocks, and each block survives a limited number of times. A small computer inside the drive hides this from you.'),
    LAB('ssd', 'Overwrite the same page several times. Look where it really goes, and count how many extra writes the clean-up costs.'),
    P('This is why a deleted file on an SSD can usually not be recovered, why drives slow down when they are nearly full, and why databases prefer to append rather than to overwrite. You will meet that idea again in [Inside a Database](#db-engine).'),
    H2('Many simple cores: the GPU', 'gpu'),
    P('A processor core is a professor: it does difficult things one after the other, and quickly. A **graphics processor** is a school of thousands of pupils who all do the same calculation at the same moment with different numbers. For pictures, and for the matrix multiplications behind [neural networks](#ml-neural), that is perfect.'),
    LAB('gpu', 'Let all threads do the same and see full efficiency. Then add a branch that splits the group, and then scattered memory accesses.'),
    P('Here is the rule of thumb for the whole chapter. A program is fast when it does the same thing to many neighbouring pieces of data. It is slow when it jumps around and decides something new at every step.'),
    H2('Practice', 'practice'),
    CHECK('mach-check', 'Check your understanding',
          Q('Which single kind of gate is enough to build every other?', [('NAND', True), ('AND', False), ('XOR', False)], 'NOR would work too. AND alone cannot turn a 1 into a 0 and back.'),
          Q('What does a loop become in machine code?', [('A jump to an earlier address, usually with a condition', True), ('A special loop instruction for every kind of loop', False)], 'You wrote one with `JNZ`.'),
          Q('Two programs do the same additions. One walks through a table by rows, the other by columns, and one is much slower. Why?', [('It keeps asking for data that are not in the cache', True), ('Its additions are more difficult', False), ('Its processor runs at a lower clock', False)], 'A cache line brings the neighbours along. Going down a column uses only one number of each line.'),
          Q('What is a register?', [('A small storage place inside the processor, where calculations happen', True), ('A list of installed programs', False)], 'Everything has to be loaded into registers before it can be added.')),
    PROJECT('mach-project', 'Extend your computer', 'intermediate', 75, ['machine code', 'assembler', 'Python'],
            H3('Write an assembler'), P('Take the small computer from this chapter. Write a function that turns text such as `loop: SUB r1 r3` and `JNZ r1 loop` into the list of numbers. Go through the text twice: first to find the address of every label, then to translate.'),
            H3('Add two instructions'), P('Add `LOADI x y`, which loads from the address that stands in register y, and `STOREI`. Without them a program cannot walk through a list. Why not?'),
            H3('Sort something'), P('Write a program for your machine that sorts eight numbers in memory. Count the steps for a sorted and for a reversed list.')),
    H2('See it for real: look at your own machine', 'real'),
    SH('''
    sysctl -n machdep.cpu.brand_string hw.memsize hw.cachelinesize
    sysctl hw.perflevel0 | grep -E "cachesize|physicalcpu:"        # the fast cores of an Apple chip
    '''),
    P('Apple’s chips use cache lines of 128 bytes instead of 64, and unusually large first-level caches. To see machine code, compile a small C function and disassemble it:'),
    SH('''
    printf 'int add(int a, int b) { return a + b; }\\n' > add.c
    clang -O2 -c add.c && objdump -d add.o
    '''),
    P('On an Apple chip you will find two instructions, `add w0, w1, w0` and `ret`. If you want to build a whole computer from NAND gates up to its operating system, the free course [Nand to Tetris](https://www.nand2tetris.org/) is the best there is. The visual [6502 simulator](http://www.visual6502.org/) shows a real processor from 1975 at work, every transistor of it.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('You have built a computer out of switches, but only as an idea. Next: [Hardware](#hardware).'),
]

CHAPTER = chapter('machine', 'Inside the Machine: From One Switch to a Program',
                  'Build a computer from a single kind of switch, program it, and learn why memory decides how fast it is.', 'computers', 130,
                  ['Build logic, an adder and a memory cell from one gate', 'Trace a program through fetch, decode, execute', 'Write a small program in machine code', 'Explain why the order in which data are read decides the speed'],
                  blocks, [('transistor', 'a switch controlled by a voltage, the basic part of every chip'),
                           ('logic gate', 'a small circuit that computes a yes-or-no function such as NAND'),
                           ('flip-flop', 'a circuit that stores one bit and changes only when the clock ticks'),
                           ('ALU', 'the part of a processor that adds, subtracts and compares'),
                           ('program counter', 'the register that holds the address of the next instruction'),
                           ('cache line', 'the piece of memory, 64 or 128 bytes, that a cache loads at once'),
                           ('pipeline (processor)', 'working on several instructions at once, each in a different stage'),
                           ('interrupt', 'a signal with which a device asks for the processor’s attention'),
                           ('DMA', 'a device copying data to memory without the processor’s help')],
                  part='found', file='020-machine.gm',
                  needs=['computers', 'py-basics', 'py-data'],
                  summary=['A transistor is a switch. NAND gates built from transistors are enough for every other logic gate, and eight full adders add bytes.',
                           'A flip-flop stores one bit and changes only when the clock ticks. A processor fetches, decodes, executes and writes back, then moves the program counter on.',
                           'Main memory is far slower than the processor. A cache keeps recently used lines next to the core, so a program that walks through neighbouring data waits less.',
                           'A pipeline works on several instructions at once, and the processor guesses which way a branch will go. An SSD writes pages and erases whole blocks, and each block wears out.'])
