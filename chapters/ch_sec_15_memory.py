from more import *

blocks = [
    P('[The Browser’s Defences](#sec-web) ended one floor below the browser, with each site in a process of its own. In 1988 a program written by a student spread through the internet by sending too many letters to a service that expected few. Thirty-eight years later, most of the serious holes in browsers and operating systems are still relatives of that trick. This chapter follows one of the longest arms races in computing: an attack, a defence, the attack that gets round it, the next defence. You will play every round in a simulation.'),
    CALLOUT('warn', 'Nothing here touches your computer', 'All labs simulate memory inside the page. The chapter explains how the defences work and why each was needed. It does not contain an exploit for a real program, and trying such things on systems that are not yours is a crime.'),
    H2('Stack and heap: a program is one long row of bytes', 'layout'),
    P('A running program sees its memory as a single row of numbered bytes. Its code and constants sit at one end. The **heap**, for data requested while running, grows in one direction. The **stack** grows towards it from the other: every function call puts a **frame** there with its local variables and a note saying where to continue afterwards.'),
    LAB('memlayout', 'Call a few functions and watch the frames pile up. Find the return address in the topmost one. The rest of this chapter is about that number.'),
    P('In languages such as Python or JavaScript you never see any of this. In C and C++ you handle addresses yourself, and nobody checks whether the byte you write belongs to the variable you meant.'),
    H2('Round one, the buffer overflow: write past the end', 'overflow'),
    P('A function reserves sixteen bytes for a name and copies in whatever arrives. If forty bytes arrive, the other twenty-four land on what lies next to it, the return address included. When the function ends, the processor continues wherever those bytes point.'),
    LAB('bufferoverflow', 'Type a longer and longer name and watch it climb over the neighbouring values. At which length does it reach the return address?'),
    RUN('''
    # a stack frame as a row of bytes: 16 for the name, 8 for a flag, 8 for the return address
    memory = bytearray(16) + (0).to_bytes(8, "little") + (0x401136).to_bytes(8, "little")

    def copy_unchecked(data):
        for i, byte in enumerate(data):
            memory[i] = byte                                  # nobody asks whether i < 16

    def show(label):
        print(f"{label:16} admin = {int.from_bytes(memory[16:24], 'little'):<5} return to {int.from_bytes(memory[24:32], 'little'):#x}")

    show("at the start")
    copy_unchecked(b"Dana")
    show("a short name")
    copy_unchecked(b"A" * 16 + b"\\x01")
    show("17 bytes")
    copy_unchecked(b"A" * 24 + (0x41414141).to_bytes(8, "little"))
    show("32 bytes")
    '''),
    P('One byte too many already changed a decision: `admin` is no longer 0. No code was injected for that. Keep this in mind, because several of the defences below protect only the return address.'),
    H2('Round two, NX: data must not run', 'nx'),
    P('The first attackers sent their own machine code along as part of the name and jumped into it. The answer is a rule in the hardware: a page of memory may be **writable or executable, not both**. Data on the stack can no longer be run.'),
    LAB('nxbit', 'Run the same overflow with the rule off and on. With the rule on, the jump still happens, and the first instruction fails.'),
    H2('Round three, return-oriented programming: use the code that is already there', 'rop'),
    P('If you may not bring your own code, borrow some. A program contains thousands of short pieces that end with “return”. Fill the stack with a list of their addresses, and each return starts the next piece. The attacker writes a program out of somebody else’s words, like a ransom note cut from newspapers. This is **return-oriented programming**.'),
    LAB('rop', 'Step through the chain. Each piece does almost nothing. Together they open a shell: a program that reads commands and runs them.'),
    H2('Round four, ASLR: move the furniture', 'aslr'),
    P('Such a list needs exact addresses. So the system loads everything at a random place each time. The attacker’s list points into empty space and the program crashes, which is much better than being taken over.'),
    LAB('aslr', 'Run the blind chain a few times. Then let the program reveal a single address. Everything in the same library has moved by the same distance, so one address gives away all of them.'),
    P('This is why a harmless-looking bug that prints an address into an error message counts as a real weakness. It is the first half of many attacks.'),
    H2('Round five, the stack canary: a tripwire', 'canary'),
    P('A straight overflow has to pass over everything between the buffer and the return address. So the compiler puts a random number there and checks it before returning. It is named after the canaries that miners took underground.'),
    LAB('stackcanary', 'Overflow blindly and the program stops itself. Then leak the number, write it back in passing, and see that a tripwire is not a wall.'),
    EX('secmem-ex-canary', 'Guard a copy', 'py',
       'Model a frame as a bytearray: `size` bytes of buffer, then 8 bytes of canary, then 8 bytes of return address. Write `make(size, canary, ret)`, `copy(frame, data)`, which copies without any check, like C, but not beyond the end of the frame, and `leave(frame, size, canary)`, which returns the return address as an integer or raises `RuntimeError` if the canary changed. Numbers are little-endian.',
       '''
       def make(size, canary, ret):
           return bytearray(size) + bytearray(canary) + bytearray(ret.to_bytes(8, "little"))

       def copy(frame, data):
           for i, byte in enumerate(data[:len(frame)]):
               frame[i] = byte

       def leave(frame, size, canary):
           if bytes(frame[size:size + 8]) != canary:
               raise RuntimeError("stack smashing detected")
           return int.from_bytes(frame[size + 8:size + 16], "little")
       ''',
       hints=['Slices of a bytearray are bytearrays. Turn them into `bytes` for the comparison.', 'The check comes before the address is used.'],
       starter='def make(size, canary, ret):\n    return bytearray(size) + bytearray(canary) + bytearray(ret.to_bytes(8, "little"))\n\ndef copy(frame, data):\n    frame[:len(data)] = data\n\ndef leave(frame, size, canary):\n    return int.from_bytes(frame[size + 8:size + 16], "little")',
       check='''
       c = bytes([0, 7, 1, 9, 2, 8, 3, 6])
       f = make(16, c, 0x401136)
       copy(f, b"Dana"); assert leave(f, 16, c) == 0x401136
       copy(f, b"A" * 40); assert len(f) == 32
       try:
           leave(f, 16, c)
       except RuntimeError:
           pass
       else:
           raise AssertionError("the overflow went unnoticed")
       f = make(16, c, 1); copy(f, b"A" * 16 + c + (0x666).to_bytes(8, "little"))
       assert leave(f, 16, c) == 0x666, "whoever knows the canary gets past it"
       ''',
       why='To reach the return address, a simple overflow has to write over the canary, and its value is different in each run. It does not help against a write that jumps over it, or against a leak that reveals it. That is why there are several protections and not one.'),
    P('Real canaries start with a zero byte. Can you see why? Functions that copy text stop at a zero, so a text that contains the right canary cannot be copied over it.'),
    H2('Round six, shadow stacks: only planned jumps', 'cfi'),
    P('The latest processors keep a second copy of all return addresses in memory that ordinary instructions cannot write to. At every return the two are compared. For jumps in the other direction, only marked targets are allowed. Apple’s chips do something related: they sign addresses with a secret key and refuse those with a wrong signature.'),
    LAB('cfi', 'Fire the chain from round three with the shadow stack off and on.'),
    TABLE(['Round', 'Attack', 'Defence', 'What gets round it'], [
        ['1', 'overwrite the return address', '–', '–'],
        ['2', 'run injected code', 'writable or executable, not both', 'borrowed code'],
        ['3', 'chain borrowed code', '–', 'random addresses, in the next round'],
        ['4', 'a chain that needs exact addresses', 'random addresses', 'one leaked address'],
        ['5', 'overflow in a straight line', 'canary', 'leaking it, or jumping over it'],
        ['6', 'any changed return address', 'shadow stack, signed pointers', 'changing data instead of addresses'],
    ]),
    P('Look at the last cell. Changing `admin` from 0 to 1 is not stopped by any of them. Every defence made attacks more expensive, and none removed the cause.'),
    H2('Remove the cause: safe languages', 'safe'),
    P('An overflow is possible only where the language lets you write past the end. Most languages do not. They pay for it with checks and a garbage collector while running. Rust found a third way: the compiler proves before the program ever runs that no memory is used after it was freed, and that nothing is changed while somebody else is reading it.'),
    LAB('ownership', 'Play compiler. Read each little program, say whether it is allowed, and compare with the verdict and its reason.'),
    P('Google reported that the share of memory bugs among all weaknesses in Android fell from 76% in 2019 to 24% in 2024 and below 20% in 2025, mainly because **new** code was written in Rust and Kotlin while the old code was left alone and slowly matured. You do not have to rewrite everything. You have to stop adding more.'),
    TABLE(['If you must write C or C++', 'Because'], [
        ['Compile with `-Wall -Wextra -O2 -D_FORTIFY_SOURCE=3 -fstack-protector-strong`', 'warnings and tripwires cost almost nothing'],
        ['Test with `-fsanitize=address,undefined`', 'the program stops at the first bad access and tells you the line'],
        ['Feed it random input with a fuzzer', 'machines are more patient than you at finding the forty-byte name'],
        ['Pass lengths together with pointers', 'most overflows are a forgotten length'],
    ]),
    H2('Spectre, Meltdown and Rowhammer: below the program', 'spectre'),
    P('In 2018 it turned out that perfectly correct programs can leak. To save time, processors guess which way a program will go and work ahead. Wrong guesses are thrown away, with one exception: whatever they loaded stays in the cache. And whether something is in the cache can be measured with a stopwatch.'),
    LAB('spectre', 'Follow one secret byte. The program never reads it officially. The time measurement at the end finds it anyway.'),
    LAB('meltdown', 'The same idea across the border between program and operating system. Then see what it costs to keep the two memories completely separate.'),
    P('Operating systems, compilers and browsers were changed within months, and computers became a few percent slower. This is also why browsers put every site into its own process, and why page scripts get only a coarse clock.'),
    LAB('rowhammer', 'The last floor: the memory chip. Read one row of cells often enough and a bit next door falls over. Count how many reads it takes, and look at what refreshing twice as often does.'),
    P('Errors can come from anywhere, then: from the program, the processor, the chip. What remains is the lesson of [threat modelling](#sec-threat): assume that something will break, and make sure it does not take everything else with it. The next chapter, [Sandboxes: Make a Break-In Boring](#sec-sandbox), is about that.'),
    H2('Practice', 'practice'),
    EX('secmem-ex-admin-byte', 'One byte too many', 'py',
       'Round one’s unchecked name copy can change neighbouring values in the frame. Write `admin_after(memory, data)` that performs that copy on `memory`, then returns the `admin` flag as an integer.',
       '''
       def admin_after(memory, data):
           for i, byte in enumerate(data):
               memory[i] = byte
           return int.from_bytes(memory[16:24], "little")
       ''',
       hints=['Re-read the buffer-overflow simulation: what sits beside the name buffer in the frame?', 'The flag is stored as a little-endian integer in the frame layout from that round.'],
       starter='def admin_after(memory, data):\n    return int.from_bytes(memory[16:24], "little")',
       check='''
       m = bytearray(16) + (0).to_bytes(8, "little") + (0x401136).to_bytes(8, "little")
       assert admin_after(m, b"Dana") == 0
       m = bytearray(16) + (0).to_bytes(8, "little") + b"\\x00" * 8
       assert admin_after(m, b"A" * 16 + b"\\x01") == 1
       ''',
       why='One byte past the end of the name is enough to change a decision variable. Several defences below protect only the return address, not neighbours like `admin`.'),
    EX('secmem-ex-nx-page', 'Writable or executable', 'py',
       'A process tries to jump into four pages. Each page is described by whether it is writable and whether it is marked executable: a data buffer `(True, False)`, program code `(False, True)`, a freshly mapped page `(False, False)`, and a page an attacker made both writable and executable `(True, True)`. Write `jump_blocked(writable, executable)` that returns `True` when NX stops that jump. Print the four results in that order.',
       '''
       def jump_blocked(writable, executable):
           return writable or not executable

       for flags in ((True, False), (False, True), (False, False), (True, True)):
           print(jump_blocked(*flags))
       ''',
       hints=['NX is about whether the processor will run the page, not about whether the bytes look like code.', 'Round two states the rule for a page that is writable and a page that is not executable.'],
       why='Injected shellcode needs memory that is both writable and executable. NX blocks that combination, which forces attackers to reuse code that is already in the program.',
       starter='def jump_blocked(writable, executable):\n    return False',
       check='''
       assert jump_blocked(True, False) is True
       assert jump_blocked(False, True) is False
       assert jump_blocked(False, False) is True
       assert jump_blocked(True, True) is True
       assert out.splitlines() == ["True", "False", "True", "True"], repr(out)
       '''),
    EX('secmem-ex-library-slide', 'Same distance for every symbol', 'py',
       'When ASLR is on, every address in one load of a library moves by the same **slide**. Write `slide(leaked, known_at_default)` to return how far the library moved, and `rebase(address, slide)` to apply that slide to another address from the same map.',
       '''
       def slide(leaked, known_at_default):
           return leaked - known_at_default

       def rebase(address, slide):
           return address + slide
       ''',
       hints=['Compare the leaked runtime address with where the same symbol sits in the default map.', 'Every symbol in one library load shifts by the same amount; apply that offset to the next address you need.'],
       starter='def slide(leaked, known_at_default):\n    return leaked\n\ndef rebase(address, slide):\n    return address',
       check='''
       assert slide(0x401200, 0x401000) == 0x200
       assert rebase(0x401136, 0x200) == 0x401336
       s = slide(0x7fff4000, 0x4000)
       assert rebase(0x4100, s) == 0x7fff4100
       ''',
       why='Return-oriented programming needs exact addresses. A single leaked pointer from a library reveals the slide, which is why error messages that print addresses are treated as security bugs.'),
    EX('secmem-ex-shadow-match', 'Planned return only', 'py',
       'Three calls left return addresses `0x401100`, `0x401180` and `0x4011c0` on the stack, and the shadow stack holds the same three addresses. An overflow then changes the top stack address to `0x41414141` and leaves the shadow stack alone. Write `first_bad_return(stack, shadow)` that returns the first stack address, from the top, that does not match the shadow copy, or `None` when every return still matches. The top of each list is the last item. Print the result for the overwritten stack and for an untouched stack.',
       '''
       def first_bad_return(stack, shadow):
           for stored, planned in zip(reversed(stack), reversed(shadow)):
               if stored != planned:
                   return stored
           return None

       shadow = [0x401100, 0x401180, 0x4011c0]
       print(hex(first_bad_return([0x401100, 0x401180, 0x41414141], shadow)))
       print(first_bad_return(list(shadow), shadow))
       ''',
       hints=['Compare from the top of the stack, because that is the return that runs next.', 'The shadow stack still holds the address the call saved.'],
       why='Shadow stacks and related checks stop any return that was not planned by the normal call path, including many return-oriented chains.',
       starter='def first_bad_return(stack, shadow):\n    return None',
       check='''
       shadow = [0x401100, 0x401180, 0x4011c0]
       assert first_bad_return([0x401100, 0x401180, 0x41414141], shadow) == 0x41414141
       assert first_bad_return(list(shadow), shadow) is None
       assert first_bad_return([0x401100, 0x401199, 0x4011c0], shadow) == 0x401199
       '''),
    CHECK('secmem-check', 'Check your understanding',
          Q('Memory cannot be both writable and executable. Which attack does this stop?', [('Running code that came with the input', True), ('Changing the variable next to the buffer', False), ('Chaining borrowed code', False)], 'The other two bring no code of their own.'),
          Q('Why is a printed memory address in an error message a security problem?', [('It reveals where a whole library was loaded', True), ('It confuses users', False)], 'All parts of a library move together, so one address is enough to know all.'),
          Q('Which measure prevents overflows instead of making them harder to use?', [('A language that checks or proves bounds', True), ('Canaries', False), ('Random addresses', False)], 'The others deal with the consequences.'),
          Q('How does Spectre get data out?', [('Through the time it takes to read from the cache', True), ('Through an overflow', False)], 'Discarded work leaves traces in the cache.')),
    H2('See it for real: let the compiler catch you', 'real'),
    P('Your Mac’s command line tools include `clang` with the address sanitizer. This program is written in C, a language in which you handle addresses yourself. It has the error from round one: `strcpy` copies until it finds a zero byte, and does not ask whether the name fits.'),
    FILE('name.c', '''
    #include <stdio.h>
    #include <string.h>

    int main(int argc, char **argv) {
        char name[16];
        if (argc > 1) strcpy(name, argv[1]);      /* no check */
        printf("Hello %s\\n", name);
    }
    '''),
    SH('''
    clang -g -fsanitize=address name.c -o name
    ./name Dana
    ./name AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA        # stops with "stack-buffer-overflow" and the line number
    '''),
    P('Repair it with `snprintf(name, sizeof name, "%s", argv[1])` and run it again. Then see which protections a finished program has: `otool -hv /bin/ls` lists the flag `PIE`, which means that its addresses are random. On Linux the script [checksec](https://github.com/slimm609/checksec) prints a table. The classic text from 1996, *Smashing the Stack for Fun and Profit*, is still worth reading once you know the later rounds.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Assume that something will break, and make sure it does not take everything else with it. Next: [Sandboxes](#sec-sandbox) take away everything a program does not need.'),
]

CHAPTER = chapter('sec-memory', 'Memory Safety: Thirty-Eight Years of One Bug',
                  'Play every round of the arms race between overflows and defences, down to the processor.', 'sec-web', 130,
                  ['Explain how an overflow takes over a program', 'Say what NX, ASLR, canaries and CFI each stop', 'Explain how Spectre leaks through timing', 'Choose tools and languages that remove the cause'],
                  blocks, [('stack frame', 'the part of the stack that belongs to one function call'),
                           ('buffer overflow', 'writing past the end of a reserved area into its neighbours'),
                           ('NX / W^X', 'the rule that memory is writable or executable, not both'),
                           ('return-oriented programming', 'building an attack out of short pieces of existing code'),
                           ('ASLR', 'loading programs and libraries at random addresses'),
                           ('canary (stack)', 'a random value in front of the return address that reveals an overflow'),
                           ('shadow stack', 'a protected second copy of return addresses'),
                           ('address sanitizer', 'a compiler option that stops a program at the first bad memory access')],
                  part='sec', file='42.07-memory.gm',
                  needs=['machine', 'os-internals', 'formats'],
                  summary=[
                      'A running program sees memory as one row of bytes. The stack holds a frame for every call, with local variables and a return address.',
                      'A buffer overflow writes past the end of that space. One extra byte can change a decision; enough bytes can change where the program continues.',
                      'NX stops injected code from running. Return-oriented programming borrows pieces that already end with return. ASLR moves the addresses; a canary reveals a straight overflow; a shadow stack keeps a second copy of return addresses.',
                      'Safe languages check or prove bounds, so the overflow cannot happen. Spectre, Meltdown and Rowhammer leak from below a correct program.',
                      'Every defence made attacks more expensive, and none removed the cause. Updates matter because the next round is already known.',
                  ])
