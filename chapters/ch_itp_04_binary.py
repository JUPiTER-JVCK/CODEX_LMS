from lib import *
from itp import *

# Field Projects P04. Chapter file 43p-4-itp-04-binary.gm. Files: labs/itp/p04-bin (hand-built ELF, universal Mach-O, PE32+).
# Labs: itpkit (a), itpmacho, itpsections (src/ws-9-itp-b.js). Facts: docs/itp-facts.md (#HEX Structure: ELF, Mach-O, PE; Symbol Demangler).
# Every sample was checked with readelf/objdump, lief and pefile when it was made; none of them does anything if run, and none should be.

PJ = 'p04-bin'
CLEAN, SUS = meta(PJ, 'hello-mac'), meta(PJ, 'hello-mac-suspect')

blocks = [
    P('''[P03](#itp-pcap) read a capture as a conversation of frames. Another structured file is an executable.
    A shared folder has a program called `hello` that everyone on the team uses. Someone noticed that the copy on the share is ''' + str(SUS['size'] - CLEAN['size']) + ''' bytes bigger than the one built last week. Is it the same program? What will it load, and what could it do?
    You will answer without ever running it. Executables are structured files like any other: a header, a list of instructions for the loader, sections of code and data, and a list of the libraries and functions they use. Reading those is **static analysis**, and it is where every examination of a program starts.'''),
    about('#HEX → Structure for ELF, Mach-O (thin and universal) and PE (imports, Rich header, the certificate table)', '#HEX → Map with entropy colouring', 'the Bytes panel’s Symbol Demangler (Itanium C++, Rust legacy and v0)'),
    danger('**Static analysis only.** Do not run, open, double-click or “just try” any file in this project, even though the book made them and they are harmless. Make that a habit you never break: a program you are examining is run, if ever, in a disposable virtual machine with no network and no shared folders, and that is not part of this project.',
           'On a Mac, Gatekeeper and quarantine attributes protect you only when a file arrives through a browser or mail. Files copied from a share or unzipped in Terminal are not checked.'),

    kit(PJ, 'The same tiny program built three ways, a tampered copy of the macOS build, and a list of mangled symbol names. They are made byte by byte by the book’s generator: none of them was compiled from real source.'),
    toolbox([
        ['Say what kind of executable it is', '#HEX → Structure (header, CPU, slices)', '`file`, `lipo -info`'],
        ['List what it will load', 'Structure → load commands (Mach-O), dynamic section (ELF), imports per DLL (PE)', '`otool -L`, `readelf -d`, `objdump -p`'],
        ['Read the sections and their permissions', 'Structure → segments and sections; PE notes “A section can be written and run”', '`otool -l`, `readelf -S`, `objdump -h`'],
        ['Spot packed or encrypted parts', '#HEX → Map, Entropy', '`ent`; a section-entropy script'],
        ['Read strings', '#HEX → Strings (ASCII, UTF-8, UTF-16; at least 4 characters)', '`strings -n 6`'],
        ['Check a signature', 'Structure shows the Mach-O code signature and the PE certificate table', '`codesign -dvvv`, `osslsigncode verify`'],
        ['Turn mangled names into readable ones', 'Bytes → Symbol Demangler', '`c++filt -_`, `rustfilt`'],
    ]),

    H2('ELF, Mach-O and PE: three formats, one idea', 'formats'),
    P('''Linux uses **ELF**, macOS uses **Mach-O**, Windows uses **PE**. [File Formats](#formats/executables) is the home of the three. They look different and say the same things: what CPU the code is for, where execution starts, which pieces are code and which are data (and with what permissions), and which libraries must be found before the program can start.'''),
    TABLE(['Question', 'ELF (Linux)', 'Mach-O (macOS)', 'PE (Windows)'], [
        ['Signature', '`7F 45 4C 46`', '`CF FA ED FE` (64-bit), `CA FE BA BE` (universal)', '`4D 5A` (“MZ”), then `PE\\0\\0` at the offset stored at 0x3C'],
        ['Libraries it needs', '`DT_NEEDED` entries in `.dynamic`', '`LC_LOAD_DYLIB` load commands', 'the import table, one entry per DLL'],
        ['Who loads them', 'the interpreter in `PT_INTERP` (`ld-linux`)', '`dyld` (`LC_LOAD_DYLINKER`)', 'the Windows loader'],
        ['Code and data', 'sections `.text`, `.rodata`, `.data`', 'segments `__TEXT`, `__DATA` with sections', 'sections `.text`, `.rdata`, `.data`'],
        ['Signature of the builder', 'none built in', '`LC_CODE_SIGNATURE`', 'the certificate table (Authenticode)'],
    ], title='Where each answer lives'),
    WIDGET('itpsections', project=PJ),
    P('''The ELF and Mach-O builds are what small programs look like: modest entropy everywhere, code read-execute, data read-write. The Windows build is different. One section, `.packed`, is **writable and executable** at once and nearly random. Programs normally never need memory that is both, because that is exactly what lets data become code. Packers need it: they ship compressed or encrypted code and unpack it into that section at run time, which is also how malware hides from a quick look. Add the imports, which include writing to the registry (`RegSetValueExA`), Windows’ store of configuration, for a program whose only job is to print a line, and the file has earned a closer look by someone with a sandbox.'''),

    H2('Load commands and dylib hijacking: what will it load?', 'load'),
    P('''On a Mac, a **universal** binary is a small big-endian header listing **slices**, each a complete program for one CPU (here `x86_64` and `arm64`), aligned on 16 KB boundaries. Inside each slice, the **load commands** tell `dyld` what to map and what to load before `main` runs. Compare the build with the copy from the share:'''),
    WIDGET('itpmacho', project=PJ),
    P('''The copy adds two libraries. `/usr/local/lib/libhelper.dylib` is outside the system folders: whoever can write to `/usr/local/lib` decides what runs inside `hello`. `@rpath/libupdate.dylib` is worse, because `@rpath` means “try each folder in the program’s `LC_RPATH` list”, and the copy adds one: `/tmp/.cache/lib`, a hidden folder under `/tmp`, which **every** user can write to. This is **dylib hijacking**: put a library with the right name where the loader will look, and your code runs with the program’s rights every time anyone starts it.'''),
    CALLOUT('why', 'Why the signature did not help',
            'Both copies are signed, but **ad hoc**: a signature with no identity, which anyone can make with `codesign -s -`. It proves the bytes have not changed since whoever signed them signed them, not who that was. On Apple silicon every program must be signed, so ad-hoc signatures are everywhere. Look for a Team ID (`codesign -dvvv` shows `TeamIdentifier`) and a notarisation ticket; an ad-hoc signature on a program from a share is no evidence of anything.'),
    CALLOUT('mac', 'iTERMiNAL checks its own tools this way',
            'iTERMiNAL bundles a few command-line tools (`rg`, `bat`, `imgcat`, `btop`, `spf`). Its release build refuses to ship any of them if it links a library anywhere but `/usr/lib` or `/System/Library`: the same rule the lab applies to `hello`.'),

    H2('Mangled symbols: names inside the program', 'symbols'),
    P('''C++ and Rust compilers **mangle** function names so that two functions with the same name in different places, or with different argument types, get different symbols. The result is unreadable but exact: `__ZN7network6client4sendEPKhm` is `network::client::send(unsigned char const*, unsigned long)`. The numbers are the lengths of the names that follow. Demangle `symbols.txt` with Bytes → Symbol Demangler or `c++filt -_` (the `-_` drops the extra underscore macOS puts in front).'''),
    SH("awk '{print $3}' symbols.txt | c++filt -_"),
    P('''Symbols are a map of what a program does, if it still has them. This list mentions a network client, a SHA-256 routine and an `updater` with `fetch`, `download`, `install` and `schedule`: a program that downloads and installs something on a schedule. That is fine for a package manager and a big finding for a program that is supposed to print “hello”. The list has two Rust names: the fetch download symbol uses v0, and the schedule symbol uses the older mangling with a hash. `c++filt` reads both.'''),
    H2('Practice', 'practice'),

    PROJECT('itp-binary-pr', 'What will this program load and do?', 'intermediate', 90, ['ELF', 'Mach-O', 'PE', 'load commands', 'imports', 'entropy', 'code signing'],
            H3('1. Question and scope'),
            P('''“Is the share’s `hello` the program we built, and if not, what does the difference let it do?” Scope: the five files; nothing is executed.'''),
            H3('2. Collect and compare'),
            P('''Hash the two macOS builds. Find the first byte where they differ: `cmp hello-mac hello-mac-suspect | head -1`, or #HEX → Compare. Is the difference in the header, the load commands or the code?'''),
            H3('3. Identify'),
            P('''For each of the four programs: format, CPU (each slice, for the universal ones), entry point, and the libraries it needs. Use Structure or `file`, `lipo -info`, `otool -L`, `readelf -d`, `objdump -p`.'''),
            H3('4. Load commands'),
            P('''List every load command of the arm64 slice of both macOS builds (`otool -arch arm64 -l`). Mark each one the suspect copy adds, and say in one line what each lets an attacker do.'''),
            H3('5. Sections and entropy'),
            P('''For the Windows build, list sections with their permissions and entropy. Explain the `.packed` section and what you would ask a colleague with a sandbox to check.'''),
            H3('6. Symbols and strings'),
            P('''Demangle `symbols.txt`. Run `strings -n 6` over the Linux build and note anything that tells you about where and how it was built (a home directory path, a compiler version).'''),
            H3('7. Report'),
            P('''Answer first: the share’s copy is not the build, and the change makes it load code from a folder anyone can write to. Then each finding with its evidence (the load command, the path), the fix (replace it from a trusted build, check `/tmp/.cache/lib` and `/usr/local/lib` on every machine that ran it), and what you could not check (the libraries’ contents: they are not in the evidence).''')),

    EX('itp-binary-ex1', 'Every library, every slice', 'terminal',
       'Show the libraries each slice of `hello-mac-suspect` loads, and its rpath list.',
       'lipo -info hello-mac-suspect\notool -arch all -L hello-mac-suspect\notool -arch arm64 -l hello-mac-suspect | grep -A2 LC_RPATH',
       hints=['`-arch all` prints each slice; LC_RPATH entries are under `path` in `otool -l`.'],
       why='A universal binary can load different libraries in each slice. An attacker who changes only the arm64 slice fools anyone who checks on an Intel Mac.'),
    EX('itp-binary-ex2', 'Section entropy in Python', 'think',
       'Without writing code: why is entropy measured per section rather than for the whole file?',
       'Because a file mixes headers, code, strings and padding. One packed section of a few kilobytes is lost in the average of a large file, but stands out clearly on its own. Tools therefore report entropy per section (or per window, as #HEX → Map does).',
       why='Averages hide the one thing you are looking for.',
       hints=['Think of a file of ten megabytes with one packed part of fifty kilobytes.', 'What does an average do with a small part that is very different?']),

    CHECK('itp-binary-check', 'Check your understanding',
          Q('A Mach-O program has `LC_RPATH /tmp/.cache/lib` and loads `@rpath/libupdate.dylib`. Why is that dangerous?',
            [('/tmp is cleared at reboot', False), ('Anyone can write to /tmp, so anyone can supply the library the program loads', True), ('@rpath is deprecated', False), ('It slows the program down', False)],
            'The loader tries each rpath folder; the first matching library runs inside the program. A world-writable folder there hands the program to any local user.'),
          Q('The program is signed. What does an ad-hoc signature prove?',
            [('That Apple checked it', False), ('That the bytes have not changed since someone, anyone, signed them', True), ('That the developer is who they say they are', False), ('That it is not malware', False)],
            'Ad hoc means no identity. Anyone can make one. Look for a Team ID and notarisation.'),
          Q('A PE section is writable, executable and has entropy 7.9. Most likely?',
            [('Normal code', False), ('Packed or encrypted code that is unpacked at run time', True), ('Debug symbols', False), ('Empty space', False)],
            'Normal code is not writable and sits around 5 to 6.5 bits per byte. W+X with near-random contents is the shape of a packer.'),
          Q('What is `__ZN7updater7installEv` demangled?',
            [('updater::install()', True), ('update::rinstall()', False), ('install(updater)', False), ('updater7install', False)],
            'N…E is a nested name; each part is its length then its text: 7 updater, 7 install; v means no arguments.')),


    H2('See it for real: your own programs', 'real'),
    P('''Look at programs you already have. Reading them changes nothing.'''),
    SH('otool -L /usr/bin/ssh'),
    SH('codesign -dvvv /usr/bin/ssh 2>&1 | grep -E "Identifier|Authority|TeamIdentifier"'),
    SH('lipo -info /usr/bin/python3'),
    SH('otool -l /Applications/Safari.app/Contents/MacOS/Safari | grep -A2 LC_RPATH'),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [P05: What does this phishing kit hide?](#itp-decode) peels a different kind of hidden content: text wrapped in layers of encoding. To look the headers up again, see [File Formats](#formats); for what an attacker does with a writable path, [Privilege Escalation: Machines, Containers and Cloud](#hack-priv).'''),]

terms = [
    ('static analysis', 'examining a program’s file without running it'),
    ('universal binary', 'a Mach-O file holding a complete program for each of several CPUs (“fat” binary)'),
    ('load command', 'an instruction in a Mach-O header telling dyld what to map or load'),
    ('rpath', 'a list of folders a program asks the loader to search for libraries named with @rpath'),
    ('dylib hijacking', 'getting a program to load an attacker’s library by placing it where the loader looks first'),
    ('import table', 'the list of DLLs and functions a Windows program uses'),
    ('packer', 'a tool that compresses or encrypts a program and unpacks it in memory when it runs'),
    ('ad-hoc signature', 'a code signature with no identity, which anyone can make'),
    ('name mangling', 'encoding a function’s full name and argument types into one symbol name'),
]

CHAPTER = chapter('itp-binary', 'P04: What Will This Program Load and Do?',
                  'Read ELF, Mach-O and PE files without running them: what each will load, which sections are code and which are data, where something is packed, what an ad-hoc signature proves, and what mangled names reveal; then find what a tampered copy changes',
                  'itp-pcap', 90,
                  ['Identify an executable’s format, CPUs and slices, and list the libraries it needs',
                   'Read Mach-O load commands and explain dylib hijacking through LC_RPATH',
                   'Use section permissions and entropy to spot packed code',
                   'Say what an ad-hoc code signature does and does not prove',
                   'Demangle C++ and Rust symbols and read them as a map of what a program does'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-04-binary.gm', section=SECTION,
                  needs=['formats', 'crypto-signatures', 'sec-memory'],
                  summary=[
                      'ELF, Mach-O and PE look different and answer the same questions: CPU, entry point, code and data, and the libraries the program needs.',
                      'A tampered copy can add a library from a folder anyone can write to. That is dylib hijacking.',
                      'An ad-hoc signature proves the bytes have not changed since someone signed them. It does not prove who that was.',
                      'A writable and executable section with high entropy is the shape of packed code.',
                      'Mangled names are a map of what a program does, if the symbols are still there.',
                  ])
