from more import *

blocks = [
    P('[Embedded Hardware](#hw-embedded) read the voltages and the buses on the pins. [Circuits](#circuits) showed where the clock comes from, among the parts round the chip. [Hardware](#hardware), before that, named the parts you can touch. Inside the Machine built a processor and the long road to its memory. Many programs now share that one machine. Your server has eight processor cores and four hundred running programs. Each program believes that it has the processor and the whole memory to itself. The operating system maintains this illusion, thousands of times a second, and it does so well that you notice it only when something goes wrong: a program that hangs, a machine that crawls although “nothing is running”, a mysterious kill at three in the morning. This chapter shows how the illusion is made, so that you understand such nights.'),
    P('What a process and a system call are, you know from [How Computers Work](#computers) and [System, Processes & macOS Tools](#system).'),
    H2('Scheduling: who gets the processor?', 'scheduling'),
    P('A clock interrupts the processor a few hundred times a second, and the kernel asks itself: go on, or somebody else’s turn? There is no answer that is best for everybody. Finish the short jobs first, and the average wait is minimal, but a long job may never get its turn. Give each a slice in rotation, and everybody feels served, but everything finishes later.'),
    LAB('cpusched', 'Put one long job in front of several short ones. Compare the waiting times of the methods, and find the one you would like for a desktop and the one for a night-time batch.'),
    EX('osin-ex-rr', 'Take turns', 'py',
       'Write `round_robin(jobs, slice)`. `jobs` is a dictionary from name to the time needed, and all are ready at time 0. Let each run for at most `slice`, then put it at the back of the queue if it is not finished. Return a dictionary from name to the time at which it finished.',
       '''
       from collections import deque

       def round_robin(jobs, slice):
           queue, now, done = deque(jobs.items()), 0, {}
           while queue:
               name, left = queue.popleft()
               run = min(left, slice)
               now += run
               if left > run:
                   queue.append((name, left - run))
               else:
                   done[name] = now
           return done
       ''',
       hints=['A `deque` has `popleft()` and `append()`.', 'The last slice of a job is usually shorter than the full slice.'],
       starter='def round_robin(jobs, slice):\n    now, done = 0, {}\n    for name, needed in jobs.items():        # one after the other, no turns\n        now += needed\n        done[name] = now\n    return done',
       check='assert round_robin({"a": 5, "b": 2, "c": 1}, 2) == {"b": 4, "c": 5, "a": 8}\nassert round_robin({"a": 5, "b": 2, "c": 1}, 100) == {"a": 5, "b": 7, "c": 8}\nassert round_robin({}, 3) == {}\nassert round_robin({"x": 4, "y": 4}, 4) == {"x": 4, "y": 8}',
       why='A short slice makes everybody respond quickly and wastes time on switching. A long one is thrifty and makes short jobs wait behind long ones. Real schedulers choose the slice by how many are waiting and how important they are.'),
    P('Linux keeps an account for each process of how much it has had. Whoever has had least goes next. `nice` changes the exchange rate: for a “nice” process the clock runs faster, so it is behind less often.'),
    LAB('cfs', 'Give one process nice 5 and compare the shares. Then let one sleep for a while and see that it is served quickly when it wakes.'),
    P('Since 2023 Linux uses a refined version (EEVDF) that also considers how urgently somebody wants their slice. The principle of the account has remained. Apple’s chips add another question, namely **which** core. Background work is sent to the economical ones, and that is why a Mac stays quiet and fast while it indexes your photos.'),
    P('The **load average** in `uptime` counts how many processes are running or want to. A load of 8 on eight cores means full. On Linux processes that wait for a disk are counted as well, so a high load with an idle processor means: look at the storage.'),
    H2('Locks and deadlocks: waiting for each other', 'locks'),
    P('Two threads want to change the same data. One has to wait. A **lock** makes sure of that. In the usual case nobody else wants it, and then it should cost nothing.'),
    LAB('futex', 'Lock and unlock without competition and count the system calls: none. Then let two threads fight over it.'),
    P('Locks are simple one by one and treacherous together. Two classics everybody should have seen. In the first, each holds what the other needs.'),
    RUN('''
    import random

    def simulate(order_a, order_b, seed):
        """Two threads each take two locks, one step at a time in random order. Do they get stuck?"""
        rng, holder = random.Random(seed), {}
        threads = {"A": [*order_a], "B": [*order_b]}
        while threads:
            ready = [t for t, todo in threads.items() if holder.get(todo[0]) in (None, t)]
            if not ready:
                return "stuck"
            t = rng.choice(ready)
            holder[threads[t].pop(0)] = t
            if not threads[t]:                                       # has both: does its work and lets go
                holder = {lock: who for lock, who in holder.items() if who != t}
                del threads[t]
        return "fine"

    for name, a, b in [("each in its own order", ["account 1", "account 2"], ["account 2", "account 1"]),
                       ("both in the same order", ["account 1", "account 2"], ["account 1", "account 2"])]:
        results = [simulate(a, b, s) for s in range(1000)]
        print(f"{name:23} stuck in {results.count('stuck')} of 1000 runs")
    '''),
    P('This is a **deadlock**. The cure is a rule and not a test: everybody takes locks in the same order, for example sorted by account number. Tests find such mistakes only by luck, because they depend on timing.'),
    P('The second classic flew to Mars. In July 1997 the Pathfinder landed, and its computer restarted itself again and again. A task of low priority held a lock that an important one needed. Then a middling task came along, pushed the low one aside, and thereby stopped the important one as well.'),
    LAB('priorityinv', 'Find the red stretch. Then switch inheritance on: whoever holds the lock borrows the priority of the one who is waiting.'),
    P('The engineers found it in a replica on earth and changed one setting on Mars by radio.'),
    H2('Virtual memory: everybody has memory to themselves', 'memory'),
    P('Two programs may both use address `0x1000`, and they never meet. The addresses a program sees are **virtual**. The processor translates each one with a table that the kernel keeps for every process. The table is divided into pieces, usually of 4 KB (16 KB on Apple’s chips), called **pages**.'),
    LAB('pagewalk', 'Enter an address and follow the four tables. Then take one that is not present and see what happens.'),
    EX('osin-ex-translate', 'Translate an address', 'py',
       'Pages are 4,096 bytes long. `table` maps page numbers to `(frame, writable)`. Write `translate(table, address, write=False)`. Raise `KeyError` if the page is missing, `PermissionError` for a forbidden write, and otherwise return the physical address: the frame number times 4,096 plus the position within the page.',
       '''
       def translate(table, address, write=False):
           page, offset = address >> 12, address & 0xFFF
           frame, writable = table[page]
           if write and not writable:
               raise PermissionError(hex(address))
           return frame << 12 | offset
       ''',
       hints=['4,096 is 2 to the power of 12. So the lowest twelve bits are the position and the rest is the page number.'],
       starter='def translate(table, address, write=False):\n    return address',
       check='T = {0: (7, True), 1: (3, False), 0x400: (0x9, True)}\nassert translate(T, 0x0123) == 0x7123\nassert translate(T, 0x1FFF) == 0x3FFF\nassert translate(T, 0x400ABC, write=True) == 0x9ABC\nfor args, error in [((T, 0x2000), KeyError), ((T, 0x1000, True), PermissionError)]:\n    try:\n        translate(*args)\n    except error:\n        continue\n    raise AssertionError(error.__name__ + " expected")',
       why='The lower twelve bits stay as they are, only the page number is looked up. The two errors are two different events in a real system: a missing page can often be fetched and the program notices nothing, a forbidden write ends it.'),
    P('Four look-ups in memory for every access would be terrible. So the last translations are kept in a tiny, very fast store, the **TLB** (translation lookaside buffer).'),
    LAB('tlb', 'Pull the working set beyond the size of the TLB and see the cliff.'),
    P('The real beauty lies in the entry “not present”. It lets the kernel **pretend**. A program asks for 10 GB, and it gets a promise. Real memory is found only when a page is touched for the first time.'),
    LAB('pagefault', 'Touch pages for the first time and for the second. Compare the three sources: empty, from a file, from the swap area.'),
    LAB('cow', 'Copy a process with `fork` and count the pages that were really copied. Then write into one.'),
    TABLE(['You see', 'It means'], [
        ['A process with 400 GB “virtual size”', 'Nothing. That is reserved address space, not memory. Look at the resident size (RSS) or, on a Mac, at “Memory” in the Activity Monitor.'],
        ['“Free memory: 80 MB”', 'Good. The rest holds copies of files, and is given back at once when needed.'],
        ['Constant swapping, everything crawls', 'The programs need more than there is. More memory, or fewer programs.'],
        ['`Killed`, and nothing in the program’s own log', 'Linux ran out of real memory and chose a victim. `journalctl -k | grep -i oom` names it.'],
        ['`Segmentation fault`', 'A program touched an address for which it has no entry.'],
    ]),
    H2('Garbage collection: who tidies up?', 'gc'),
    P('A program in C must return every piece of memory itself, and forgets some. In Python, Java, Go and JavaScript the runtime does it. But how does it know what nobody needs any more? It starts with everything that is certainly in use, follows all references, and whatever it did not reach is rubbish.'),
    LAB('gc', 'Cut one reference and let it collect. Then build a circle of two objects that only know each other.'),
    P('Python counts references and frees most objects immediately. In addition it searches for circles from time to time. A “memory leak” in such languages is therefore nearly always something else: a list or a cache that somebody still holds on to and that only ever grows.'),
    H2('Files: a name is not a file', 'files'),
    P('A folder, which Unix calls a directory, is a table of names and numbers. The number leads to the **inode**, and that is the file: owner, rights, size, times, and where the data are. The name is not in it. That explains several oddities. A file can have two names. Renaming takes the same time for 1 KB and 1 TB. And a deleted log file continues to fill the disk as long as a program has it open.'),
    LAB('inode', 'Choose a block far back in a large file and follow the chain. Compare the number of disk reads with those for the first block.'),
    RUN('''
    POINTERS = 4096 // 4                    # a block of 4 KB holds 1,024 pointers of 4 bytes

    def way(block):
        """How to reach a block in the classic layout with 12 direct pointers."""
        if block < 12:
            return ["inode", f"direct {block}"]
        block -= 12
        for depth, name in enumerate(["single", "double", "triple"], 1):
            if block < POINTERS ** depth:
                steps = [block // POINTERS ** d % POINTERS for d in reversed(range(depth))]
                return ["inode", name] + steps
            block -= POINTERS ** depth
        raise ValueError("file too large")

    for offset in [0, 50_000, 10_000_000, 9_000_000_000]:
        print(f"byte {offset:>13,}: ", " -> ".join(map(str, way(offset // 4096))))
    print(f"largest file: {(12 + POINTERS + POINTERS ** 2 + POINTERS ** 3) * 4096 / 2 ** 40:.1f} TB")
    '''),
    P('Newer file systems such as APFS and ext4 store “from here, 5,000 blocks in a row” instead of single pointers. The inode has remained.'),
    SH('''
    ls -li notes.txt                         # the first number is the inode
    ln notes.txt same.txt && ls -li *.txt    # two names, one file, link count 2
    sudo lsof +L1                            # files that are open and no longer have a name
    '''),
    H2('Event loops: Ten thousand connections, one thread', 'io'),
    P('A server is mostly waiting: for a slow phone, a database, a disk. One thread per connection wastes memory on waiting. One thread for all needs a way to ask: “which of these has something for me?” The old calls had to look at every single one each time.'),
    LAB('epoll', 'Raise the number of connections from 100 to 10,000 while only a few are active.'),
    P('`epoll` on Linux and `kqueue` on the Mac let the kernel keep the list of those that are ready. Nginx (a web server), Node.js (a runtime that runs JavaScript outside the browser) and Python’s `asyncio` are built on it. The newest interface goes one step further. Program and kernel share two rings in memory: orders in one, results in the other.'),
    LAB('iouring', 'Compare the number of system calls for the same work.'),
    P('How can one thread serve them all? Each customer is a function that pauses whenever it has to wait, and says how long. The loop wakes whoever is next. Here is the core of `asyncio` in ten lines, with a clock that jumps instead of ticking.'),
    RUN('''
    import heapq

    def customer(name, work, wait):
        for step in range(2):
            yield wait                                    # "wake me when the network has answered"
            yield -work                                   # a calculation: nobody else runs meanwhile
        print(f"{clock:7.3f} s  {name} is served")

    def loop(tasks):
        global clock
        waiting = [(0.0, i, t) for i, t in enumerate(tasks)]
        while waiting:
            when, i, task = heapq.heappop(waiting)
            clock = max(clock, when)
            for pause in task:
                if pause >= 0:
                    heapq.heappush(waiting, (clock + pause, i, task))
                    break
                clock -= pause

    clock = 0.0
    loop([customer("Ari", 0.001, 0.05), customer("Dana", 0.001, 0.05), customer("Leo", 0.001, 0.08)])
    print("the same with one customer whose request takes long to compute:")
    clock = 0.0
    loop([customer("Ari", 0.001, 0.05), customer("Dana", 2.0, 0.05), customer("Leo", 0.001, 0.08)])
    '''),
    P('In the first run all three are served in the time of one. In the second, Dana’s calculation holds everybody up, although Ari and Leo have long since had their answer from the network. If an `asyncio` or Node.js server stutters, look for the function that computes instead of waiting, and move it to a thread or a process of its own.'),
    H2('How a debugger stops a program', 'debugger'),
    LAB('breakpoint', 'Set a breakpoint and look at the byte. Then let the program run into it.'),
    P('The debugger writes into the program’s code, and the operating system allows that only to the owner, and on a Mac only with an additional permission. That is why `lldb` cannot attach to Apple’s own programs. The projects in [P10](#itp-triage) use such tools for a real investigation.'),
    H2('Practice', 'practice'),
    CHECK('osin-check', 'Check your understanding',
          Q('The load is 30 on eight cores, and the processors are 95% idle (Linux). Where do you look?', [('At the disks or network storage', True), ('At the program with the highest CPU usage', False)], 'Processes waiting for storage count towards the load.'),
          Q('You delete a log file of 50 GB and the disk stays full. Why?', [('A program still has the file open', True), ('The bin has to be emptied', False)], 'Only the name is gone. `lsof +L1` finds the program. Restart it or let it reopen its log.'),
          Q('Two threads each take two locks, in different order. What do you do?', [('Decide on one order for everybody', True), ('Test for longer', False)], 'Then a circle cannot arise.'),
          Q('Why is `fork` quick even for a process with 20 GB?', [('Only the table is copied, and pages only when somebody writes to them', True), ('20 GB are quick to copy', False)], 'That is copy-on-write.')),
    P('The project needs a Linux machine. On a Mac, Docker Desktop, OrbStack, Colima and Apple’s `container` start a small Linux virtual machine. You can also use a Linux machine or a virtual machine.'),
    PROJECT('osin-project', 'Catch the slow one', 'intermediate', 75, ['Linux', 'performance', 'diagnosis'],
            H3('Build three patients'), P('Write three small programs: one that computes endlessly, one that keeps allocating memory, and one that reads a large file with `O_DIRECT` (a flag that asks the kernel to skip its cache) or after dropping the cache, over and over.'),
            H3('Examine them'), P('Run each on a Linux machine and note what `uptime`, `vmstat 1`, `free -h`, `iostat -x 1` and `top` show. Which column betrays which patient?'),
            H3('Write the card'), P('Make a card with five commands and one line each: “if this number is high, then …”. Hang it next to your screen.')),
    H2('See it for real: look over the kernel’s shoulder', 'real'),
    SH('''
    vm_stat 1 | head -4                                  # pages: free, active, faults, copy-on-write
    memory_pressure | tail -1                            # the honest answer to "is there enough memory?"
    sysctl vm.swapusage hw.pagesize
    sudo fs_usage -w -f filesys | head -20               # every file access of every program, live
    sample Finder 1 | head -40                           # where a program spends its time
    '''),
    P('On Linux the first minute belongs to the list by Brendan Gregg, [Linux Performance Analysis in 60,000 Milliseconds](https://netflixtechblog.com/linux-performance-analysis-in-60-000-milliseconds-accc10403c55). The free textbook [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/) covers everything here properly and with humour.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The kernel keeps the programs of one machine apart and lets them share it. How two machines talk to each other is still open. Next: [C and Memory](#c-memory) stays inside one process and asks what a C program does with the bytes it is given. After that, [How Networks Work](#networks) follows the bytes from one machine to another. Later, [Containers](#containers) use the processes, memory and files of this chapter, and add namespaces and cgroups, and [Cloud Computing](#cloud) rents such a machine by the hour.'),
]

CHAPTER = chapter('os-internals', 'Inside the Operating System',
                  'How one machine pretends to be hundreds, and how to read the signs when the illusion cracks.', 'servers', 110,
                  ['Explain how a scheduler shares the processor', 'Avoid deadlocks', 'Translate a virtual address and explain a page fault', 'Read load, memory and I/O figures correctly'],
                  blocks, [('scheduler', 'the part of the kernel that decides which process runs next'),
                           ('deadlock', 'two or more parties waiting for each other for ever'),
                           ('virtual memory', 'a private view of memory for every process, translated by the hardware'),
                           ('page fault', 'an access to a page that is not in memory yet, or not allowed'),
                           ('copy-on-write', 'sharing memory until somebody changes it'),
                           ('OOM killer', 'the mechanism that ends a process when Linux runs out of memory'),
                           ('event loop (server)', 'one thread that serves many connections by handling whichever is ready')],
                  part='srv', file='39a-os.gm',
                  needs=['machine', 'system', 'computers'],
                  summary=['A scheduler shares the processor. Round robin gives each job a slice; Linux keeps an account of how much each process has had.',
                           'A lock lets one thread change shared data. Threads that take two locks in different orders can deadlock; the cure is one order for everybody.',
                           'Each process sees virtual addresses. The hardware translates them with a table of pages. A page that is not present causes a page fault, which the kernel can often satisfy without the program noticing.',
                           'A folder is a table of names. The inode is the file. One thread can serve many connections by handling whichever is ready.'])
