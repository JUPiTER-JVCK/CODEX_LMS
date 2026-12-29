# Outline: C and Memory

This file is an outline for Step 2A. It is not the finished chapter. British spelling throughout. No exploit steps: the chapter teaches how C uses memory and how to catch mistakes, not how to attack programs.

Chapter identity: ID `c-memory`, proposed title **C and Memory: Addresses You Must Honour**.

---

## Goals

After this chapter the reader can:

- Compile and run a small C program on a Mac with `clang`, and read a crash or sanitizer report well enough to find the faulty line.
- Explain what a pointer is, how it differs from the integer that prints the same way, and why dereferencing a bad pointer is undefined behaviour.
- Draw how locals live on the stack, how a call creates a frame, and how `malloc` and `free` use the heap; link to virtual memory in `#os-internals` without re-teaching page tables.
- Name a register as a small store inside the CPU, follow a call and its return, and recognise a branch and a loop in a short C function. `#re-malware` later names the registers on x86-64 and arm64 and steps those shapes in a listing.
- Spot common mistakes (buffer overrun, use-after-free, double-free, leak, uninitialised read) in short examples and fix them with bounds-aware APIs and pairing rules.
- Run a program under AddressSanitizer and UndefinedBehaviourSanitizer, interpret the first report, and say what each sanitizer is good at.
- Read a disassembly listing and a struct layout well enough to follow `#machine`’s `objdump` example and later static analysis of binaries (for example `#itp-binary` and any dedicated reverse-engineering chapter the expand plan adds).

The chapter prepares readers for `#sec-memory`: they arrive already comfortable with addresses, frames and sanitizers, so the security chapter can focus on attack and defence rather than what a pointer is.

---

## Position in the book

| Item | Value |
| --- | --- |
| Part | 5, Hardware and Operating Systems (`found`) |
| Proposed order | After `#os-internals`, before `#networks` |
| Reading-order note | Matches the reserved place for deeper memory teaching in `docs/restructure/PLAN.md` (after `os-internals`). The lead adds the chapter to `data/placements.json`; this outline agent does not edit that file. |
| Neighbours | Before: `#os-internals` (virtual memory, processes, GC mentioned). After: `#networks`. Later consumers: `#sec-memory`, `#formats/executables`, `#itp-binary`, `#re-malware`, Field Projects that read Mach-O/ELF without running untrusted code. |
| Level | **intermediate** |
| Planned chapter time | **165 minutes** (project states its own time and is outside this total). Target band 160–180 per `docs/expand/PLAN.md`. |

```text
… → machine → hardware → os-internals → c-memory → networks → …
                                                      ↓
                                            (much later) sec-memory
```

---

## Prerequisites

Proposed `needs` (at most three):

1. `#os-internals` — each process has its own address space; virtual versus physical; stack and heap named in the GC section.
2. `#formats` — bytes, endianness, reading a struct in a file; executable sections at first sight.
3. `#py-errors` — reading a traceback to a line; the habit of fixing one bug at a time.

`#machine` is a strong link for “why addresses exist” and the existing `clang` / `objdump` snippet, not a required slot. `#computers` is a link for CPU/RAM/disk latency, not a `needs` slot.

---

## What the book already covers (link, do not reteach)

| Where | Topic | This chapter |
| --- | --- | --- |
| `#computers/hardware` | CPU, RAM, storage, latency ladder | One sentence and a link when discussing why malloc can be slow. |
| `#machine` | Gates, fetch/decode/execute, caches, DRAM, `objdump -d` on one function | Link when disassembling a compiled function; do not reteach the pipeline. |
| `#hardware` | Placeholder (Gotti writes) | Do not cite as teaching. Opening may acknowledge the gap as today’s `os-internals` does. |
| `#os-internals/memory` | Virtual addresses, pages, page faults, copy-on-write | Home is OS view; this chapter is the **programmer’s** view of stack, heap and pointers inside one process. At most two sentences plus link. |
| `#os-internals/gc` | “C must return every piece” | Quote and expand in the heap section; do not reteach tracing GC. |
| `#sec-memory/layout` | Simulated stack/heap in the page | Security chapter keeps the attack narrative; **this chapter is the home** for real C layout and for learning sanitizers in depth. `#sec-memory/real` should shrink to a short reminder plus link here if both teach `clang -fsanitize=address`. |
| `#formats` | Hex dumps, executables | Link for struct layout and section names. |
| `#py-modules` | `ctypes` optional mention only | Not a second ctypes tutorial. |
| `#itp-binary` | Static analysis of binaries | Link forward: symbols and sections make more sense once you have written C. |

Note, 28 December 2026: the rule not to write `hardware` is replaced. `docs/media/PLAN.md`, decision 1, lets agents write it.

---

## What this chapter is not

- Not an exploit or penetration-testing lesson. No stack-smashing walkthrough, no shellcode, no ROP. `#sec-memory` owns that story in simulation.
- Not operating-system memory management (page replacement, TLB policy). That stays in `#os-internals`.
- Not a full C language course. Cover what memory needs, and what later reading of compiled code needs: types, functions, arrays, pointers, `malloc`/`free`, safe interfaces, registers at first sight, calls and stack frames, branches and loops. Do not teach the x86-64 or arm64 calling conventions; `#re-malware` owns those names.
- Not Rust or C++. Mention them in one paragraph when comparing manual memory.

---

## Sections and labs

Section IDs are proposals for `H2(..., 'id')`; the coding agent checks for clashes before build.

### 1. Why C here (`why-c`)

- Opening: Python and JavaScript hide addresses; C and C++ (and much of the systems stack) do not. You already met virtual memory; now you meet what a single program does inside its allowance.
- Install nothing new: Xcode Command Line Tools / `clang` as in `#machine`.
- **Lab `lab-cmem-compile`:** in the page, read a captured `clang` error for a missing semicolon and point at the faulty line. The reader does not compile here. Compiling belongs in **See it for real**.

### 2. Values, types and object representations (`types`)

- `int`, `char`, `size_t`; `sizeof`; unsigned versus signed; two’s complement at the level `#formats` already uses.
- **Runnable:** print sizes; show that `char` is one byte.
- Link `#formats` for endianness when storing multi-byte values in a buffer.

### 3. Pointers and addresses (`pointers`)

- Address-of `&`, dereference `*`, `NULL`; pointer versus integer (do not cast blindly).
- Diagram: variable in memory, arrow from pointer to object.
- **Lab `lab-cmem-pointers`:** in the page, swap two integers through pointers and read the captured `%p` addresses from a run made before the chapter was written. ASLR is noted in one sentence; detail stays in `#sec-memory`.

### 4. Arrays, strings and pointer arithmetic (`arrays`)

- Array decay to pointer; `char *` and null-terminated strings; bounds not checked by the language.
- Contrast with Python slices: no length attached.
- **Exercise hook:** walk a buffer with an index versus a pointer (thinking exercise).

### 5. The stack: calls and frames (`stack`)

- Local variables, parameters, return address in conceptual diagram only (no exploit geometry).
- A call creates a frame. The frame holds the locals and the place the call returns to. A nested call creates a second frame. Returning removes that frame.
- Recursion depth and stack overflow mentioned; link `#sec-memory/layout` for the security view later.
- **Lab `lab-cmem-stack`:** in the page, read captured addresses of locals from nested calls and see the addresses move “down” the stack. Optional: compare with `#sec-memory`’s simulated layout after readers reach that chapter.

### 6. Registers, branches and loops (`control`)

- A register is a small store inside the CPU. A value the program is using now may sit in a register. A local whose address is taken lives in the frame.
- A call puts the arguments and the result somewhere the next instruction can find. This chapter shows that idea with one short function. It does not name `rdi` or `X0`; `#re-malware` does that on both machines.
- `if` chooses a branch. A loop repeats a body while a test stays true. Show one short C function of each shape, and say that the compiled form jumps.
- **Lab `lab-cmem-branch`:** in the page, read a function that returns the larger of two numbers, and a counted loop, beside captured output from a run made before the chapter was written. Leave the machine-specific listing to `#re-malware`. Compiling belongs in **See it for real**.
- Link `#machine` for fetch and execute. Do not reteach the pipeline.

### 7. The heap: `malloc` and `free` (`heap`)

- Request lifetime longer than the call; `malloc`, `free`, `calloc`, `realloc`; always check for `NULL`.
- Ownership rule: every `malloc` has exactly one `free` on every path.
- **Lab `lab-cmem-heap`:** in the page, build a dynamic list of lines, free each node, and count allocations against frees. ASan belongs in **See it for real**.

### 8. Common bugs (`bugs`)

- Table: bug name, one-line symptom, typical cause.
  - Buffer overrun (write past end)
  - Use-after-free
  - Double-free
  - Memory leak
  - Uninitialised read
  - Invalid free (not from `malloc`)
- Short buggy snippets only; fix with `snprintf`, `strlcpy` on BSD/macOS, explicit lengths, and discipline.
- **Warning box (new, not locked):** undefined behaviour means the compiler may assume your code is correct; crashes can be far from the mistake.
- No attacker narrative.

### 9. Sanitizers (`sanitizers`)

- **Home** for AddressSanitizer and UndefinedBehaviourSanitizer on macOS/`clang`.
- Show captured reports from `-g -fsanitize=address` and `-fsanitize=undefined` for the small bugs in section 8. The page uses that captured output. It does not run `clang`.
- **Lab `lab-cmem-sanitizer`:** read a captured sanitizer report and match its first frame to the faulty line. The report is real output captured before the chapter is written. Do not invent the text.
- Mention `-fsanitize=address` pairs with leak detection at process exit; do not teach MSan (needs whole-program instrumentation).
- Link forward: `#sec-memory` defences assume programmers still write C/C++.

### 10. From source to bytes (`compile`)

- Preprocessor, compile, link; `.o` file; `objdump -d` on one function (extend `#machine` example).
- In that listing, point at a register use, a call, a branch and a loop back, and match each to the C line. Keep the names generic. `#re-malware` repeats the reading on x86-64 and arm64.
- Relate text, data, bss, stack, heap regions to what the linker allocates (conceptual; details of ELF/Mach-O stay in `#formats` / `#itp-binary`).
- **Lab `lab-cmem-disasm`:** compare two captured `objdump` listings, from before and after one line of C changed, and find the instruction that changed. Recompiling belongs in **See it for real**.

### 11. Command reference (`reference`)

- Cards grouped here if runs exceed three: `clang`, `lldb` break-on-crash (minimal), `leaks` on macOS as optional note (ASan preferred for teaching).

### 12. Common mistakes (`common-mistakes`)

- `scanf("%s")` into a fixed buffer; `sizeof` on a pointer; returning address of local; freeing stack memory; confusing `char *` with string object.

### 13. Practice (`practice`)

See **Practice** below.

### 14. See it for real (`real`)

- Compile and run with `clang` here, including a sanitizer build of a small utility such as an argument copy. Keep files in `data/book.json` lab kit if the lead approves. Capture the compiler and sanitizer output the in-page labs will show.
- Optional: `sample` binary from the book with symbols stripped versus not, as foreshadowing for `#itp-binary` (static only).

### 15. Key terms and what comes next (`glossary-and-next-steps`)

- Terms listed under **Goals**, including register, stack frame, call, branch and loop.
- Next: `#networks`. Later: `#sec-memory` when the reader reaches Defensive Security, and `#re-malware` after `#c-memory` exists.

---

## Labs summary

| Lab ID | Section | Purpose |
| --- | --- | --- |
| `lab-cmem-compile` | `why-c` | Read a captured compiler error |
| `lab-cmem-pointers` | `pointers` | `&`, `*`, swap |
| `lab-cmem-stack` | `stack` | Frame addresses |
| `lab-cmem-branch` | `control` | Branch and counted loop in C |
| `lab-cmem-heap` | `heap` | Linked list allocate/free |
| `lab-cmem-sanitizer` | `sanitizers` | Read a captured sanitizer report |
| `lab-cmem-disasm` | `compile` | Compare captured listings; call, branch and loop |

Seven labs. Each one works in the page offline, from captured real output. Compiling with `clang` belongs in **See it for real**.

---

## Practice

Proposed practice IDs (verified absent from `docs/restructure/baseline.json` and `chapters/`):

| ID | Kind | Title | Skill |
| --- | --- | --- | --- |
| `cmem-ex-swap` | Exercise (py) | Model swap with indices | Mirrors pointer swap logic in Python before C |
| `cmem-ex-bounds` | Exercise (py) | Copy with a length check | `copy(dst, dst_len, src)` raises on overrun |
| `cmem-ex-leak` | Exercise (think) | Find the leak | Trace a short C listing with one missing `free` |
| `cmem-ex-sanitizer` | Exercise (terminal) | Read an ASan report | Match report line to source line from a supplied log |
| `cmem-check` | Checkpoint | Check your understanding | Stack versus heap, who frees, what ASan catches |
| `cmem-project` | Project | Mini allocator audit | Audit a 40-line C module: list bugs, fix, re-run with sanitizers |

Project levels (for `cmem-project#0`, …): scope → fix bugs → demonstrate clean sanitizer run.

---

## Time budget (formula in `tools/restructure.py`)

Rough mix for **165 minutes**:

| Item | Count | Minutes |
| ---: | ---: | ---: |
| Prose | ~9,500 words | 47.5 |
| Code / terminal | ~80 lines | 13 |
| Runnable blocks | 6 | 3 |
| Labs | 7 | 35 |
| Python exercises | 2 | 24 |
| Terminal / thinking | 2 | 10 |
| Checkpoint | 1 | 1 |
| Project | 1 | 40 (stated separately on project) |

Adjust during Step 2A so the measured total falls in 160–180.

---

## Sources

Primary references for the coding agent (check versions on the author’s Mac before quoting commands):

- [C18 standard, draft n2310](https://www.open-std.org/jci1/sc22/wg14/www/docs/n2310.pdf) — definitions of undefined behaviour and object representation (conceptual only; do not quote standardese in the chapter).
- Apple: [Address Sanitizer](https://developer.apple.com/documentation/xcode/address-sanitizer) and Xcode documentation for `-fsanitize=address` / `undefined`.
- Kernighan & Ritchie, *The C Programming Language*, 2nd ed. — chapters on pointers and structures (pedagogical tone reference).
- [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/) — stack and heap in process memory (link alongside `#os-internals`).
- `#machine` and `#sec-memory` sources already in the book — keep terminology aligned (stack frame, return address named but not exploited).

---

## Open questions for Gotti

1. **Overlap with `#sec-memory/real`:** Should ASan be taught only here, with `#sec-memory` linking back, or kept in both with different examples?
2. **Placement file:** Confirm `c-memory` immediately after `os-internals` (before `networks`) rather than after `networks` to keep Part 5 hardware/OS together.
3. **Later reverse-engineering chapter:** The expand plan mentions using this chapter before a dedicated RE chapter not yet in the repo. Confirm whether `needs` should eventually include `c-memory` for that chapter or only a link from it.
4. **Lab kit C files:** May Step 2A add small `.c` files under `data/book.json` lab paths, or should all examples live as `[file]` blocks only?

---

## Proposed new IDs (chapter and practice)

| ID | Kind |
| --- | --- |
| `c-memory` | Chapter |
| `cmem-ex-swap` | Exercise |
| `cmem-ex-bounds` | Exercise |
| `cmem-ex-leak` | Exercise |
| `cmem-ex-sanitizer` | Exercise |
| `cmem-check` | Checkpoint |
| `cmem-project` | Project |
| `lab-cmem-compile` | Apex lab (register in `packages/apex` if used) |
| `lab-cmem-pointers` | Apex lab |
| `lab-cmem-stack` | Apex lab |
| `lab-cmem-branch` | Apex lab |
| `lab-cmem-heap` | Apex lab |
| `lab-cmem-sanitizer` | Apex lab |
| `lab-cmem-disasm` | Apex lab |

Section IDs: `why-c`, `types`, `pointers`, `arrays`, `stack`, `control`, `heap`, `bugs`, `sanitizers`, `compile`, `reference`, `common-mistakes`, `practice`, `real`, `glossary-and-next-steps`.