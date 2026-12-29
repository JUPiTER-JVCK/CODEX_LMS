from more import *

MISSING_C = r'''
#include <stdio.h>

int main(void) {
    int n = 3
    printf("%d\n", n);
    return 0;
}
'''

SIZES_C = r'''
#include <stdio.h>
#include <stddef.h>
int main(void) {
    printf("char %zu\n", sizeof(char));
    printf("int %zu\n", sizeof(int));
    printf("size_t %zu\n", sizeof(size_t));
    printf("int * %zu\n", sizeof(int *));
    return 0;
}
'''

SIZES_OUT = '''
char 1
int 4
size_t 8
int * 8
'''

SWAP_C = r'''
#include <stdio.h>

void swap(int *a, int *b) {
    int tmp = *a;
    *a = *b;
    *b = tmp;
}

int main(void) {
    int x = 7, y = 19;
    printf("before x=%d y=%d\n", x, y);
    printf("&x=%p &y=%p\n", (void *)&x, (void *)&y);
    swap(&x, &y);
    printf("after  x=%d y=%d\n", x, y);
    printf("&x=%p &y=%p\n", (void *)&x, (void *)&y);
    return 0;
}
'''

SWAP_OUT = '''
before x=7 y=19
&x=0x16b30ad98 &y=0x16b30ad94
after  x=19 y=7
&x=0x16b30ad98 &y=0x16b30ad94
'''

PTRINT_C = r'''
#include <stdio.h>
int main(void) {
    int n = 42;
    int *p = &n;
    printf("n=%d *p=%d\n", n, *p);
    printf("p as pointer %p\n", (void *)p);
    printf("p as integer %lu\n", (unsigned long)p);
    return 0;
}
'''

PTRINT_OUT = '''
n=42 *p=42
p as pointer 0x16d572d88
p as integer 6129397128
'''

WALK_C = r'''
#include <stdio.h>
int main(void) {
    char buf[] = "Ada";
    for (int i = 0; buf[i] != '\0'; i++)
        printf("index %d byte %c\n", i, buf[i]);
    for (char *p = buf; *p != '\0'; p++)
        printf("pointer %c\n", *p);
    printf("strlen-like length %zu\n", (size_t)(sizeof buf - 1));
    return 0;
}
'''

WALK_OUT = '''
index 0 byte A
index 1 byte d
index 2 byte a
pointer A
pointer d
pointer a
strlen-like length 3
'''

SZPTR_C = r'''
#include <stdio.h>
void show(int a[4]) {
    printf("sizeof a in show %zu\n", sizeof a);
}
int main(void) {
    int a[4] = {1, 2, 3, 4};
    printf("sizeof a in main %zu\n", sizeof a);
    show(a);
    return 0;
}
'''

SZPTR_OUT = '''
sizeof a in main 16
sizeof a in show 8
'''

STACK_C = r'''
#include <stdio.h>

void inner(int n) {
    int local = n * 10;
    printf("inner  n=%d local=%d  &n=%p &local=%p\n", n, local, (void *)&n, (void *)&local);
}

void outer(int n) {
    int local = n + 1;
    printf("outer  n=%d local=%d  &n=%p &local=%p\n", n, local, (void *)&n, (void *)&local);
    inner(n);
    printf("outer after inner  local=%d\n", local);
}

int main(void) {
    int local = 1;
    printf("main   local=%d  &local=%p\n", local, (void *)&local);
    outer(2);
    printf("main after outer local=%d\n", local);
    return 0;
}
'''

STACK_OUT = '''
main   local=1  &local=0x16bc56d98
outer  n=2 local=3  &n=0x16bc56d6c &local=0x16bc56d68
inner  n=2 local=20  &n=0x16bc56d2c &local=0x16bc56d28
outer after inner  local=3
main after outer local=1
'''

BRANCH_C = r'''
#include <stdio.h>

int larger(int a, int b) {
    if (a > b)
        return a;
    return b;
}

int sum_to(int n) {
    int s = 0;
    for (int i = 1; i <= n; i++)
        s += i;
    return s;
}

int main(void) {
    printf("larger(4, 9) = %d\n", larger(4, 9));
    printf("larger(9, 4) = %d\n", larger(9, 4));
    printf("sum_to(5) = %d\n", sum_to(5));
    return 0;
}
'''

HEAP_C = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct node {
    char *line;
    struct node *next;
};

int allocs = 0, frees = 0;

void *xmalloc(size_t n) {
    void *p = malloc(n);
    if (!p) {
        fprintf(stderr, "out of memory\n");
        exit(1);
    }
    allocs++;
    return p;
}

void xfree(void *p) {
    free(p);
    frees++;
}

int main(void) {
    const char *src[] = {"alpha", "bravo", "charlie", NULL};
    struct node *head = NULL, *tail = NULL;
    for (int i = 0; src[i]; i++) {
        struct node *n = xmalloc(sizeof *n);
        n->line = xmalloc(strlen(src[i]) + 1);
        strcpy(n->line, src[i]);
        n->next = NULL;
        if (!head) head = n; else tail->next = n;
        tail = n;
    }
    for (struct node *p = head; p; p = p->next)
        printf("%s\n", p->line);
    while (head) {
        struct node *n = head->next;
        xfree(head->line);
        xfree(head);
        head = n;
    }
    printf("allocs=%d frees=%d\n", allocs, frees);
    return 0;
}
'''

HEAP_OUT = '''
alpha
bravo
charlie
allocs=6 frees=6
'''

OVER_C = r'''
#include <stdio.h>
#include <string.h>

int main(void) {
    char name[8];
    strcpy(name, "too-long-name");
    printf("%s\n", name);
    return 0;
}
'''

COPY_ASAN = r'''
=================================================================
==10216==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6020000000d4 at pc 0x000100e2ecc4 bp 0x00016f936d00 sp 0x00016f9364b0
WRITE of size 8 at 0x6020000000d4 thread T0
    #0 0x000100e2ecc0 in __asan_memcpy+0x330 (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x3ecc0)
    #1 0x0001004c8874 in fill copy.c:5
    #2 0x0001004c8838 in main copy.c:10
    #3 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

0x6020000000d4 is located 0 bytes after 4-byte region [0x6020000000d0,0x6020000000d4)
allocated by thread T0 here:
    #0 0x000100e31274 in malloc+0x78 (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41274)
    #1 0x0001004c882c in main copy.c:9
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

SUMMARY: AddressSanitizer: heap-buffer-overflow copy.c:5 in fill
'''

OVER_ASAN = r'''
=================================================================
==66574==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x00016d336ce8 at pc 0x0001032daaf4 bp 0x00016d336cb0 sp 0x00016d336460
WRITE of size 14 at 0x00016d336ce8 thread T0
    #0 0x0001032daaf0 in strcpy+0x458 (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x3aaf0)
    #1 0x000102ac8930 in main over.c:6
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

Address 0x00016d336ce8 is located in stack of thread T0 at offset 40 in frame
    #0 0x000102ac881c in main over.c:4

  This frame has 1 object(s):
    [32, 40) 'name' (line 5) <== Memory access at offset 40 overflows this variable
HINT: this may be a false positive if your program uses some custom stack unwind mechanism, swapcontext or vfork
      (longjmp and C++ exceptions *are* supported)
SUMMARY: AddressSanitizer: stack-buffer-overflow over.c:6 in main
'''

UAF_C = r'''
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *p = malloc(sizeof *p);
    *p = 42;
    free(p);
    printf("%d\n", *p);
    return 0;
}
'''

UAF_ASAN = r'''
=================================================================
==66584==ERROR: AddressSanitizer: heap-use-after-free on address 0x6020000000d0 at pc 0x0001025b88f4 bp 0x00016d846d40 sp 0x00016d846d38
READ of size 4 at 0x6020000000d0 thread T0
    #0 0x0001025b88f0 in main uaf.c:8
    #1 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

0x6020000000d0 is located 0 bytes inside of 4-byte region [0x6020000000d0,0x6020000000d4)
freed by thread T0 here:
    #0 0x000102fa5368 in free+0x7c (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41368)
    #1 0x0001025b88a0 in main uaf.c:7
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

previously allocated by thread T0 here:
    #0 0x000102fa5274 in malloc+0x78 (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41274)
    #1 0x0001025b8834 in main uaf.c:5
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

SUMMARY: AddressSanitizer: heap-use-after-free uaf.c:8 in main
'''

DBL_ASAN = r'''
=================================================================
==66593==ERROR: AddressSanitizer: attempting double-free on 0x6020000000d0 in thread T0:
    #0 0x000100d91368 in free+0x7c (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41368)
    #1 0x0001004285c8 in main dbl.c:6
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

0x6020000000d0 is located 0 bytes inside of 4-byte region [0x6020000000d0,0x6020000000d4)
freed by thread T0 here:
    #0 0x000100d91368 in free+0x7c (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41368)
    #1 0x0001004285c0 in main dbl.c:5
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

previously allocated by thread T0 here:
    #0 0x000100d91274 in malloc+0x78 (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41274)
    #1 0x0001004285b4 in main dbl.c:4
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

SUMMARY: AddressSanitizer: double-free dbl.c:6 in main
'''

BADFREE_ASAN = r'''
=================================================================
==66665==ERROR: AddressSanitizer: attempting free on address which was not malloc()-ed: 0x00016b17ace0 in thread T0
    #0 0x0001057b5368 in free+0x7c (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41368)
    #1 0x000104c84708 in main badfree.c:5
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

Address 0x00016b17ace0 is located in stack of thread T0 at offset 32 in frame
    #0 0x000104c845f4 in main badfree.c:3

  This frame has 1 object(s):
    [32, 36) 'n' (line 4) <== Memory access at offset 32 is inside this variable
HINT: this may be a false positive if your program uses some custom stack unwind mechanism, swapcontext or vfork
      (longjmp and C++ exceptions *are* supported)
SUMMARY: AddressSanitizer: bad-free badfree.c:5 in main
'''

OVF_UBSAN = r'''
-2147483648
ovf.c:6:22: runtime error: signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'
SUMMARY: UndefinedBehaviorSanitizer: undefined-behavior ovf.c:6:22
'''

UNINIT_WARN = r'''
uninit.c:5:20: warning: variable 'n' is uninitialized when used here [-Wuninitialized]
    5 |     printf("%d\n", n);
      |                    ^
uninit.c:4:10: note: initialize the variable 'n' to silence this warning
    4 |     int n;
      |          ^
      |           = 0
1 warning generated.
'''

UNINIT_OUT = '''
-230047656
'''

LEAK_ASAN = r'''
==66863==AddressSanitizer: detect_leaks is not supported on this platform.
'''

COPYOK_OUT = '''
too-lon
'''

LAYOUT_OUT = '''
sizeof item 12
offset label 0
offset count 8
sizeof label 8
'''

HELLO_E = r'''
int main(void) {
    printf("%d\n", 3);
    return 0;
}
'''

ADD_DIS = r'''
add.o:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000000000 <ltmp0>:
       0: d10043ff     	sub	sp, sp, #0x10
       4: b9000fe0     	str	w0, [sp, #0xc]
       8: b9000be1     	str	w1, [sp, #0x8]
       c: b9400fe8     	ldr	w8, [sp, #0xc]
      10: b9400be9     	ldr	w9, [sp, #0x8]
      14: 0b090100     	add	w0, w8, w9
      18: 910043ff     	add	sp, sp, #0x10
      1c: d65f03c0     	ret
'''

CALL_C = r'''
int twice(int n) {
    return n + n;
}

int sum_twice(int n) {
    int s = 0;
    for (int i = 1; i <= n; i++) {
        if (i > 0)
            s += twice(i);
    }
    return s;
}
'''

CALL_DIS = r'''
callmain:	file format mach-o arm64

Disassembly of section __TEXT,__text:

0000000100000460 <_twice>:
100000460: d10043ff    	sub	sp, sp, #0x10
100000464: b9000fe0    	str	w0, [sp, #0xc]
100000468: b9400fe8    	ldr	w8, [sp, #0xc]
10000046c: b9400fe9    	ldr	w9, [sp, #0xc]
100000470: 0b090100    	add	w0, w8, w9
100000474: 910043ff    	add	sp, sp, #0x10
100000478: d65f03c0    	ret

000000010000047c <_sum_twice>:
10000047c: d10083ff    	sub	sp, sp, #0x20
100000480: a9017bfd    	stp	x29, x30, [sp, #0x10]
100000484: 910043fd    	add	x29, sp, #0x10
100000488: b81fc3a0    	stur	w0, [x29, #-0x4]
10000048c: b9000bff    	str	wzr, [sp, #0x8]
100000490: 52800028    	mov	w8, #0x1                ; =1
100000494: b90007e8    	str	w8, [sp, #0x4]
100000498: 14000001    	b	0x10000049c <_sum_twice+0x20>
10000049c: b94007e8    	ldr	w8, [sp, #0x4]
1000004a0: b85fc3a9    	ldur	w9, [x29, #-0x4]
1000004a4: 6b090108    	subs	w8, w8, w9
1000004a8: 5400022c    	b.gt	0x1000004ec <_sum_twice+0x70>
1000004ac: 14000001    	b	0x1000004b0 <_sum_twice+0x34>
1000004b0: b94007e8    	ldr	w8, [sp, #0x4]
1000004b4: 71000108    	subs	w8, w8, #0x0
1000004b8: 5400010d    	b.le	0x1000004d8 <_sum_twice+0x5c>
1000004bc: 14000001    	b	0x1000004c0 <_sum_twice+0x44>
1000004c0: b94007e0    	ldr	w0, [sp, #0x4]
1000004c4: 97ffffe7    	bl	0x100000460 <_twice>
1000004c8: b9400be8    	ldr	w8, [sp, #0x8]
1000004cc: 0b000108    	add	w8, w8, w0
1000004d0: b9000be8    	str	w8, [sp, #0x8]
1000004d4: 14000001    	b	0x1000004d8 <_sum_twice+0x5c>
1000004d8: 14000001    	b	0x1000004dc <_sum_twice+0x60>
1000004dc: b94007e8    	ldr	w8, [sp, #0x4]
1000004e0: 11000508    	add	w8, w8, #0x1
1000004e4: b90007e8    	str	w8, [sp, #0x4]
1000004e8: 17ffffed    	b	0x10000049c <_sum_twice+0x20>
1000004ec: b9400be0    	ldr	w0, [sp, #0x8]
1000004f0: a9417bfd    	ldp	x29, x30, [sp, #0x10]
1000004f4: 910083ff    	add	sp, sp, #0x20
1000004f8: d65f03c0    	ret
'''

LLDB_OUT = r'''
(lldb) target create "./crash"
Current executable set to '/tmp/cmem-capture/crash' (arm64).
(lldb) run
Process 67205 launched: '/tmp/cmem-capture/crash' (arm64)
Process 67205 stopped
* thread #1, queue = 'com.apple.main-thread', stop reason = EXC_BAD_ACCESS (code=1, address=0x0)
       frame #0: 0x0000000100000480 crash`main at crash.c:4:20
   1   	#include <stdio.h>
   2   	int main(void) {
   3   	    int *p = 0;
-> 4   	    printf("%d\n", *p);
    	                   ^
   5   	    return 0;
   6   	}
Target 0: (crash) stopped.
'''

COPYARG_C = r'''
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    char name[16];
    if (argc < 2) {
        fprintf(stderr, "usage: copyarg WORD\n");
        return 1;
    }
    if (strlen(argv[1]) >= sizeof name) {
        fprintf(stderr, "too long\n");
        return 1;
    }
    snprintf(name, sizeof name, "%s", argv[1]);
    printf("%s\n", name);
    return 0;
}
'''

AUDIT_C = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct item {
    char label[8];
    int count;
};

static int made = 0;

static struct item *make(const char *src, int count) {
    struct item *it = malloc(sizeof *it);
    strcpy(it->label, src);          /* no bound */
    it->count = count;
    made++;
    return it;
}

static void show(struct item *it) {
    printf("%s %d\n", it->label, it->count);
}

int main(void) {
    struct item *first = make("alpha", 1);
    struct item *second = make("bravo-too-long", 2);
    show(first);
    show(second);
    free(first);
    show(first);                     /* use after free */
    free(second);
    free(second);                    /* double free */
    printf("made %d\n", made);
    return 0;
}
'''

AUDIT_ASAN = r'''
=================================================================
==67230==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6020000000fc at pc 0x0001049b2af4 bp 0x00016bdded10 sp 0x00016bdde4c0
WRITE of size 15 at 0x6020000000fc thread T0
    #0 0x0001049b2af0 in strcpy+0x458 (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x3aaf0)
    #1 0x000104020934 in make audit.c:14
    #2 0x000104020898 in main audit.c:26
    #3 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

0x6020000000fc is located 0 bytes after 12-byte region [0x6020000000f0,0x6020000000fc)
allocated by thread T0 here:
    #0 0x0001049b9274 in malloc+0x78 (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41274)
    #1 0x000104020924 in make audit.c:13
    #2 0x000104020898 in main audit.c:26
    #3 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

SUMMARY: AddressSanitizer: heap-buffer-overflow audit.c:14 in make
'''

LEAKLIST_C = r'''
#include <stdlib.h>
#include <string.h>
struct node { char *line; struct node *next; };
int main(void) {
    struct node *n = malloc(sizeof *n);
    n->line = malloc(6);
    strcpy(n->line, "alpha");
    n->next = NULL;
    free(n);          /* line is still allocated */
    return 0;
}
'''

RETLOCAL_WARN = r'''
retlocal.c:3:13: warning: address of stack memory associated with local variable 'n' returned [-Wreturn-stack-address]
    3 |     return &n;
      |             ^
1 warning generated.
'''

blocks = [
    P('The last chapter gave every process a private view of memory. The addresses you met there were virtual: each program sees its own numbered bytes, and the hardware translates them. That chapter kept the operating-system view, with pages, faults and copy-on-write. This chapter stays inside one process and asks what a C program does with the bytes it is given. Python and JavaScript hide addresses. C does not. You will compile small programs with `clang`, read a crash or a sanitizer report well enough to find the faulty line, and honour the addresses you are handed.'),
    P('[How Computers Work](#computers) treated memory as a numbered row of bytes. [Inside the Machine](#machine) built a processor that fetches instructions from those numbers. [Hardware](#hardware) named the memory itself. [Inside the Operating System](#os-internals) then showed that each process has its own allowance. Now you meet the programmer’s view of that allowance: types, pointers, the stack, the heap, and the tools that catch a bad access before it becomes a mystery.'),
    P('Nothing new needs installing if you already have the Xcode Command Line Tools from the machine chapter. The labs in this chapter work offline from captured compiler and program output. Compiling with `clang` belongs in [See it for real](#c-memory/real).'),
    CALLOUT('note', 'What this chapter will not do',
            'This is not an exploit lesson. It teaches how C uses memory and how to catch mistakes. Attack stories stay in [Memory Safety](#sec-memory). There is no stack-smashing walkthrough here, and no tour of borrowed return addresses.'),

    H2('Why C here: addresses the language will not hide', 'why-c'),
    P('A Python list knows its length. A JavaScript string knows its length. A C array is a row of values and nothing else. If you write past the last element, the language does not stop you. The next bytes belong to something else: another local, a neighbour on the heap, or a region the process is not allowed to touch. That is why C still sits under operating systems, databases, language runtimes and much of the network stack. The cost of the speed and the control is that you must honour every address you use.'),
    P('The habit from [Errors, Debugging & Testing](#py-errors) still holds. Read the report, find the line, fix one bug, run again. A C compiler error looks different from a Python traceback, but it still names a file and a line. A crash often happens far from the mistake, because undefined behaviour lets the compiler assume your program is correct. The sanitizers later in this chapter pull the report back to the line that broke the rule.'),
    P('Start with a program that cannot even compile. The compiler’s reply is the first skill of this chapter: read the file name, the line number and the caret.'),
    FILE('missing.c', MISSING_C),
    P('The compiler has already rejected this file. In the lab, click the source line you think it named. The captured error appears after you choose.'),
    WIDGET('cmemcompile', id='cmem-compile', title='Read a compiler error',
           about='The compiler has already run. Click the source line you think is wrong. The captured error appears after you choose. Compiling with clang belongs in See it for real.'),
    P('The first line of the captured error is the one to read: `missing.c:4:14` means file `missing.c`, line 4, column 14. The caret sits after the `3`, where a semicolon was expected. The later lines are the compiler showing its work. They are useful, and they are not a second error. The lab keeps that captured error hidden until you choose a line.'),
    P('Once a program compiles, `./a.out` or the name you gave with `-o` runs it. A non-zero exit status is the program’s way of saying that something went wrong. Sanitizers use a distinctive status as well, often 134 on this Mac when they abort. Read the text they print; the number alone is not the diagnosis.'),

    H2('Values, types and object representations', 'types'),
    P('C is typed. An `int` is a whole number of a fixed width. A `char` is the smallest addressable unit, one byte. A `size_t` is an unsigned type wide enough to hold the size of any object the implementation can create. `sizeof` asks how many bytes a type or an object occupies. The answer is a compile-time fact for ordinary types, and it is not the same as “how many elements this array has” once the array has become a pointer.'),
    P('On the Mac that compiled the examples in this chapter, the sizes came out as follows. Your machine should agree for these four on a 64-bit system, and you should still print them rather than trust a table.'),
    FILE('sizes.c', SIZES_C),
    TEXT(SIZES_OUT),
    P('`char` is one byte, as promised. `int` is four. `size_t` and a pointer to `int` are eight. That last fact matters: a pointer is itself an object, stored in memory, and it has a size. The integer it points at has a different size. Mixing the two is a common source of truncated addresses.'),
    P('Signed integers on the machines you will meet use [two’s complement](#computers/negative-numbers-two-s-complement), the representation already used in How Computers Work. An unsigned type of the same width holds only values from zero upwards, and wrapping of unsigned arithmetic is defined. Signed overflow is not: it is undefined behaviour. [File Formats](#formats) showed that a multi-byte number in a file also has an **endianness**, the order of its bytes. The same choice sits inside a C object in memory. When you copy an `int` into a buffer byte by byte, you are exposing that representation, and a reader on another machine may expect the opposite order.'),
    RUN('''
    # a model of the sizes printed by sizes.c on the capturing Mac
    sizes = {"char": 1, "int": 4, "size_t": 8, "int *": 8}
    for name, n in sizes.items():
        print(f"{name} occupies {n} byte" + ("s" if n != 1 else ""))
    print("four ints occupy", 4 * sizes["int"], "bytes")
    ''', out='''
    char occupies 1 byte
    int occupies 4 bytes
    size_t occupies 8 bytes
    int * occupies 8 bytes
    four ints occupy 16 bytes
    '''),
    P('A **struct** packs several fields into one object. The compiler may insert unused bytes so that a field starts at an address the hardware likes. Those unused bytes are **padding**. A later section prints a real layout. For now, remember that `sizeof` of a struct can be larger than the sum of the field sizes, and that a file format may pack more tightly than a C struct in memory.'),

    H2('Pointers and addresses', 'pointers'),
    P('A **pointer** is a value whose meaning is “the address of an object of this type”. The operator `&` takes the address of an object. The operator `*` **dereferences** a pointer: it names the object that lives at that address. `NULL` is the pointer that points at no object. Dereferencing `NULL`, or any address that does not name a live object of the right type, is undefined behaviour. The process may crash at once, or it may continue with nonsense. You cannot treat “it seemed to work” as proof.'),
    P('A pointer and an integer can print in similar ways, and they are still different types. Casting a pointer to an integer is sometimes necessary when you print or store an address. Casting an arbitrary integer back to a pointer and dereferencing it is how accidents start. Print pointers with `%p` and a cast to `void *`. Do not print them with `%d`.'),
    FILE('ptrint.c', PTRINT_C),
    TEXT(PTRINT_OUT),
    P('In that captured run, `n` and `*p` were both 42: the pointer named the same integer. `%p` printed a hexadecimal address. The same bits printed as an unsigned integer became a decimal number. The value that names the place and the value stored in the place are not interchangeable, even when both look like numbers.'),
    ASCII('''
    pointer p                 object n
    +------------------+      +--------+
    |  address of n    | ---> |   42   |
    +------------------+      +--------+
         p                         *p
         &n  is the same address as p, while p still points at n
    '''),
    P('The diagram is the whole idea. The pointer holds an address. The arrow is a picture of that address. Changing `p` moves the arrow. Changing `*p` changes the object. A function that should change a caller’s integer must receive a pointer to that integer, because C passes arguments by copying their values. Copying an `int` gives the function its own copy. Copying a pointer still names the caller’s object.'),
    FILE('swap.c', SWAP_C),
    TEXT(SWAP_OUT),
    P('The captured run shows the swap working, and it shows that the addresses of `x` and `y` did not change. Only the integers stored there changed. Address space layout randomisation, introduced later in Memory Safety, can move those addresses from one run to the next. One sentence is enough here: do not treat a captured address as a constant of the machine. The shape of the printout is what you reuse.'),
    WIDGET('cmempointers', id='cmem-pointers', title='Swap through pointers',
           about='Step through a swap that writes through addresses. The numbers and the %p addresses come from one captured run.'),
    RUN('''
    cells = {100: 7, 104: 19}

    def swap(a, b):
        tmp = cells[a]
        cells[a] = cells[b]
        cells[b] = tmp

    print("before", cells[100], cells[104])
    swap(100, 104)
    print("after ", cells[100], cells[104])
    ''', out='''
    before 7 19
    after  19 7
    '''),
    P('The Python model uses dictionary keys as stand-ins for addresses. The C program does the same work with real addresses. In both, the swap never copies the two integers into a third pair of names that the caller cannot see. It writes through the names of the places.'),

    H2('Arrays, strings and pointer arithmetic', 'arrays'),
    P('An array is a row of objects of one type. The name of an array, used in most expressions, becomes a pointer to its first element. That conversion is called **decay**. After decay, the pointer does not carry the length. `sizeof` on the array in the function that defined it still knows the size. `sizeof` on the decayed pointer knows only the size of a pointer. Bounds are not checked by the language. An index of 4 on an array of 4 elements is already past the end.'),
    FILE('szptr.c', SZPTR_C),
    TEXT(SZPTR_OUT),
    P('In `main`, `sizeof a` was 16: four integers of four bytes. Inside `show`, the parameter `int a[4]` had already decayed, and `sizeof a` was 8, the size of a pointer on this Mac. The compiler warned that `sizeof` on an array function parameter would return the size of `int *`. Believe the warning.'),
    P('A C **string** is a sequence of `char` values ending in a zero byte, written `\'\\0\'`. The type `char *` is only a pointer. It may point at a string, at a single character, or at nothing useful. There is no length attached. `strlen` walks until it finds the zero. A buffer that is not terminated makes `strlen` walk into neighbouring memory. Python slices carry their bounds. A C string does not.'),
    FILE('walk.c', WALK_C),
    TEXT(WALK_OUT),
    P('The index walk and the pointer walk printed the same three letters. Both stopped at the zero byte that the initialiser `"Ada"` stored after the `a`. The length printed as 3 is `sizeof buf - 1`: four bytes in the array, one of them the terminator. A pointer to the same letters would not have that `sizeof`.'),
    P('Pointer arithmetic is defined in units of the pointed-to type. If `p` points at `buf[0]`, then `p + 1` points at `buf[1]`, one `char` later. For an `int *`, `p + 1` moves by `sizeof(int)` bytes. Walking off the end and then dereferencing is undefined, even if you never write. Comparing a pointer with one past the last element is allowed; dereferencing that one-past pointer is not.'),
    RUN('''
    buf = list("Ada") + [0]
    i = 0
    while buf[i] != 0:
        print("index", i, "byte", buf[i])
        i += 1
    ''', out='''
    index 0 byte A
    index 1 byte d
    index 2 byte a
    '''),
    P('Ask yourself, without writing a program yet: if you walk the same buffer with an index, you still need a stop rule. What plays the part of `len(buf)` when the C array has decayed to a pointer? The honest answers are “a separate length you pass in” or “a terminator you promised to store”. Guessing is not a third answer.'),

    H2('The stack: calls and frames', 'stack'),
    P('A **local variable** lives for one call of its function. C places those locals, the parameters, and the place the call must return to, in a **stack frame**. A call creates a frame. A nested call creates a second frame on top of the first. Returning removes that frame. After the return, the locals of the finished call are gone. A pointer that still names one of them is a dangling pointer.'),
    P('The stack is a region of the process address space that grows as calls nest. [Inside the Operating System](#os-internals) already named the stack and the heap in the garbage-collection section. This chapter does not reteach page tables. It only needs the programmer’s picture: frames pile up, and they come off in reverse order.'),
    ASCII('''
    higher addresses
    +---------------------------+
    | main   local = 1          |  frame of main
    +---------------------------+
    | outer  n, local           |  frame of outer, created by the call
    +---------------------------+
    | inner  n, local           |  frame of inner, created by the nested call
    +---------------------------+
    lower addresses   (in the captured run below, addresses decreased as calls nested)
    '''),
    P('The diagram is conceptual. It shows three frames and a return path. It is not a map of an attack. Recursion is nested calls of the same function. Each call needs a frame. A recursion that never stops exhausts the stack allowance and the process dies. Memory Safety later shows a security view of the same layout. Here the point is lifetime: a local is valid only while its frame exists.'),
    FILE('stack.c', STACK_C),
    TEXT(STACK_OUT),
    P('Read the captured addresses. `main`’s local sat at `0x16bc56d98`. `outer`’s parameter and local sat lower, at `0x16bc56d6c` and `0x16bc56d68`. `inner` sat lower still. After `inner` returned, `outer` still printed `local=3`. After `outer` returned, `main` still printed `local=1`. Each frame kept its own locals, and a finished frame did not disturb the caller’s.'),
    WIDGET('cmemstack', id='cmem-stack', title='Frames of nested calls',
           about='Step through nested calls. The addresses are from one captured run. Lower addresses sit further down the stack on this machine.'),
    RUN('''
    frames = []

    def call(name, local):
        frames.append((name, local))
        print("enter", name, "depth", len(frames), "locals", [f[1] for f in frames])
        if name == "main":
            call("outer", 3)
        elif name == "outer":
            call("inner", 20)
        frames.pop()
        print("leave", name, "depth", len(frames))

    call("main", 1)
    ''', out='''
    enter main depth 1 locals [1]
    enter outer depth 2 locals [1, 3]
    enter inner depth 3 locals [1, 3, 20]
    leave inner depth 2
    leave outer depth 1
    leave main depth 0
    '''),
    P('The Python model uses a list as the stack of frames. The C program uses real addresses. Both show the same rule: enter, nest, leave in reverse order. Returning the address of a local breaks that rule, because the frame is gone and the address still looks usable. The compiler warned about exactly that:'),
    TEXT(RETLOCAL_WARN),

    H2('Registers, branches and loops', 'control'),
    P('[Inside the Machine](#machine) already defined a **register** as a small store inside the processor, the only place where the processor can calculate. A value the program is using now may sit in a register. A local whose address is taken, with `&`, has to live in the frame, because an address must name a place in memory. The compiler decides which values stay in registers. You do not have to, unless you are reading a listing.'),
    P('A **call** puts the arguments and, later, the result somewhere the next instruction can find. This chapter shows that idea with one short function. It does not name the registers that a particular chip uses for arguments. A later reverse-engineering chapter will do that on each machine. Fetch and execute stay in the machine chapter; the pipeline is not reteught here.'),
    P('An `if` chooses a **branch**. The compiled form tests a condition and jumps to one of two places. A **loop** repeats a body while a test stays true. The compiled form jumps backwards. You already wrote that shape as `JNZ` on the small computer in the machine chapter. C’s `for` and `while` become the same kind of jump.'),
    FILE('branch.c', BRANCH_C),
    P('Read `larger` and `sum_to`. Predict the three printed numbers, then check them in the lab. The captured run stays hidden until you check.'),
    WIDGET('cmembranch', id='cmem-branch', title='A branch and a counted loop',
           about='Read the two functions, predict the printed numbers, then compare with the captured run. The captured output appears after you check. Compiling belongs in See it for real.'),
    P('`larger` returns the greater of two numbers. The captured run printed 9 for both orders of 4 and 9. `sum_to` counted from 1 to 5 and printed 15. Those three lines are the whole observable behaviour. The listing in the compile section shows the jumps that produced them. The lab keeps the captured run hidden until you check.'),
    RUN('''
    def larger(a, b):
        return a if a > b else b

    print("larger(4, 9)", larger(4, 9))
    print("larger(9, 4)", larger(9, 4))
    s = 0
    for i in range(1, 6):
        s += i
    print("sum_to(5)", s)
    ''', out='''
    larger(4, 9) 9
    larger(9, 4) 9
    sum_to(5) 15
    '''),
    P('A register is fast and unnamed in C source. If you write `&n`, you force `n` into the frame so that the address is real. That is why a pointer to a local is legal while the call lasts, and why taking the address of a value that lived only in a register would make no sense.'),

    H2('The heap: malloc and free', 'heap'),
    P('Locals die with their call. Some data must live longer: a line read from a file, a list whose length is not known in advance, a buffer you will return to the caller. The **heap** is the region used for that. `malloc` asks for a block of a given number of bytes and returns a pointer to it, or `NULL` if the request cannot be met. Always check for `NULL` before you write through the pointer. `calloc` asks for space for several elements and fills it with zeros. `realloc` grows or shrinks a block and may move it, so the old pointer must not be used after a successful `realloc` unless you assigned the new result back.'),
    P('Inside the Operating System said: “A program in C must return every piece of memory itself, and forgets some.” That sentence is the ownership rule. Every `malloc` has exactly one `free` on every path that still holds the pointer. Freeing twice is a double-free. Freeing a pointer that did not come from `malloc`, `calloc` or `realloc` is an invalid free. Using a pointer after `free` is a use-after-free. Forgetting to free is a leak: the process keeps the block until it exits.'),
    P('`malloc` can be slow compared with using a local, because the allocator must find a free block and the bytes may be far from the processor. [How Computers Work](#computers) has the latency ladder. The correctness rule still comes first: a fast leak is still a leak.'),
    FILE('heap.c', HEAP_C),
    TEXT(HEAP_OUT),
    P('The captured run built three nodes. Each node needed two allocations: one for the `struct node`, one for the characters of the line. Three lines therefore made six allocations. The program printed the three words, freed each line and each node, and printed `allocs=6 frees=6`. A mismatch would have been a leak or a double-free, depending on which count was larger.'),
    WIDGET('cmemheap', id='cmem-heap', title='A list on the heap',
           about='Build the same three-line list as the captured program, then free every node. Each node costs two allocations: the node and its line. AddressSanitizer belongs in See it for real.'),
    RUN('''
    heap = {}
    next_id = 1
    allocs = frees = 0

    def malloc(n):
        global next_id, allocs
        i = next_id
        next_id += 1
        heap[i] = [None] * n
        allocs += 1
        return i

    def free(i):
        global frees
        del heap[i]
        frees += 1

    a = malloc(1); heap[a][0] = "alpha"
    b = malloc(1); heap[b][0] = "bravo"
    print(heap[a][0], heap[b][0])
    free(a); free(b)
    print("allocs", allocs, "frees", frees, "left", len(heap))
    ''', out='''
    alpha bravo
    allocs 2 frees 2 left 0
    '''),
    P('Rust and C++ can wrap the same heap with ownership rules or destructors. The bytes still come from an allocator, and a C interface still needs the pairing rule. One paragraph is enough: those languages can make the rule harder to break. They do not make the heap disappear.'),

    H2('Common bugs: the mistakes the language will allow', 'bugs'),
    P('The language will compile most of the mistakes in this table. Some will crash at once. Some will print a plausible wrong answer. Some will wait until a later line, which is why a crash site is a poor place to start reading.'),
    TABLE(['Bug', 'One-line symptom', 'Typical cause'], [
        ['Buffer overrun', 'A write lands past the end of an array', '`strcpy` or an index with no length check'],
        ['Use-after-free', 'A read or write uses a pointer after `free`', 'The pointer was not cleared, and a later line still trusts it'],
        ['Double-free', 'The allocator reports a second `free` of the same block', 'Two paths both believe they own the pointer'],
        ['Memory leak', 'The process grows, or a count of frees is short', 'A `malloc` with no matching `free` on some path'],
        ['Uninitialised read', 'A variable prints a surprising number', 'A local was never given a value'],
        ['Invalid free', 'A free of a stack object or of an interior pointer', '`free(&local)` or `free(p + 1)`'],
    ]),
    CALLOUT('warn', 'Undefined behaviour is not a polite crash',
            'When the standard says a program’s behaviour is undefined, the compiler may assume the program never does that thing. The crash, if there is one, can land far from the line that broke the rule. A sanitizer report is more useful than a guess based on the last line that happened to run.'),
    P('A short overrun looks like this. The destination holds eight bytes. The source string is longer. `clang` already warned that the fortified `strcpy` would overflow, and AddressSanitizer then stopped the run:'),
    FILE('over.c', OVER_C),
    TEXT(OVER_ASAN),
    P('The SUMMARY line names `over.c:6`, the `strcpy`. The shadow map is for later; the first useful facts are the bug name, WRITE or READ, the size, and the first frame that names your file.'),
    P('Fix copies with a bound. `snprintf(dst, dst_len, "%s", src)` writes at most `dst_len` bytes and always terminates when `dst_len` is at least 1. On macOS and other BSD systems, `strlcpy(dst, src, dst_len)` does the same for a plain copy and returns the length of `src`, so you can see truncation. A captured `strlcpy` into eight bytes produced `too-lon`: seven letters and a terminator. Truncation is visible if you check the return value. A silent `strcpy` is not.'),
    TEXT(COPYOK_OUT),
    P('Use-after-free is a lifetime bug. The pointer still holds an address. The object at that address is no longer yours. The sanitizer report later in the chapter is from this program:'),
    FILE('uaf.c', UAF_C),
    TEXT(UAF_ASAN),
    P('Double-free and invalid free produce their own SUMMARY names. Here are the captured first lines of those reports, shortened to the frames and the SUMMARY:'),
    TEXT(DBL_ASAN),
    TEXT(BADFREE_ASAN),
    P('An uninitialised local is not required to hold zero. A captured run of a program that printed an uninitialised `int` wrote `-230047656`. UndefinedBehaviourSanitizer did not stop that particular read. `clang -Wall` did warn:'),
    TEXT(UNINIT_OUT),
    TEXT(UNINIT_WARN),
    P('Treat the warning as an error in your own builds: compile with `-Wall -Wextra`, and initialise locals. A leak is quieter still. The next section says what AddressSanitizer on this Mac will and will not report.'),

    H2('Sanitizers: stop at the first bad access', 'sanitizers'),
    P('This chapter is the home for AddressSanitizer and UndefinedBehaviourSanitizer on macOS with `clang`. Compile with `-g` so that reports can name files and lines. `-fsanitize=address` instruments loads and stores and surrounds allocations with poisoned bytes. `-fsanitize=undefined` catches operations such as signed overflow. You can combine them: `-fsanitize=address,undefined`.'),
    P('AddressSanitizer is good at overflows, use-after-free, double-free and invalid free. It stops at the first bad access and prints a report. UndefinedBehaviourSanitizer is good at operations the language leaves undefined even when no pointer is wild: signed overflow, some shifts, a null pointer used in ways the sanitizer recognises. Neither sanitizer replaces a bounds check in the source. They make the check you forgot become a report instead of a heisenbug.'),
    P('On the Mac that captured these examples, leak detection at process exit was not available:'),
    TEXT(LEAK_ASAN),
    P('So this chapter does not pretend that `-fsanitize=address` will print a leak report here. Count allocations against frees, as the heap lab did, and treat a short free count as a leak. MemorySanitizer needs whole-program instrumentation and is not the teaching tool here. `clang` on this Mac rejected `-fsanitize=memory` for the local target.'),
    P('A signed overflow under UndefinedBehaviourSanitizer still produced a wrapped print, and then the report. The program’s `printf` ran; the sanitizer still named the line:'),
    FILE('ovf.c', r'''
    #include <stdio.h>
    #include <limits.h>

    int main(void) {
        int n = INT_MAX;
        printf("%d\n", n + 1);
        return 0;
    }
    '''),
    TEXT(OVF_UBSAN),
    P('Read a report from the top. The ERROR line names the bug. The next line says READ or WRITE and a size. The first frame that names your source file is the line that touched the bad address. Later frames say who called that function, and earlier allocator frames say where the block was allocated or freed. The SUMMARY line repeats the bug and the line. The shadow-byte dump is a map of poisoned and live bytes; you can ignore it until the frames are not enough.'),
    WIDGET('cmemsanitizer', id='cmem-sanitizer', title='Read a sanitizer report',
           about='Click the source line named by the first frame of the captured AddressSanitizer report. The report is captured sanitizer output.'),
    P('[Memory Safety](#sec-memory) later assumes that programmers still write C and C++. Its defences sit around programs that can still contain these bugs. Arriving there with addresses, frames and sanitizers already familiar leaves that chapter free to talk about attack and defence.'),

    H2('From source to bytes: compile, link and read a listing', 'compile'),
    P('A `.c` file is not yet a program. The **preprocessor** handles `#include` and `#define`, and produces a translation unit with the macros expanded. The compiler turns that into an object file, usually with suffix `.o`. The linker joins object files and libraries into an executable. You can stop after each step: `clang -E` for the preprocessor, `clang -c` for the object file, and a final `clang` with no `-c` to link.'),
    FILE('hello.c', r'''
    #include <stdio.h>
    #define N 3
    int main(void) {
        printf("%d\n", N);
        return 0;
    }
    '''),
    P('After `clang -E hello.c`, the last lines of the captured preprocessor output were:'),
    TEXT(HELLO_E),
    P('`N` had become `3`. The `#include` had been replaced by the contents of the header, which is why the full `-E` output is long. `clang -c hello.c` then wrote `hello.o`. Linking that object produced a program that printed `3`.'),
    P('[Inside the Machine](#machine) already compiled `int add(int a, int b) { return a + b; }` with `clang -O2 -c` and listed it with `objdump -d`. This section extends that reading at `-O0`, without optimisation, so that stores and loads stay visible. The listing names registers. Treat those names as numbered stores. This chapter does not assign calling-convention roles to them.'),
    TEXT(ADD_DIS),
    P('Read the listing as a story of one function. The first instruction makes room on the stack. The next stores copy the two incoming values into that frame. Two loads bring them back into registers. The `add` computes the sum. The stack room is released, and `ret` returns. A register use and a return are visible in these eight lines. This listing has no call, no branch and no loop.'),
    P('Change the C to `return a - b`, recompile, and list again. In the lab, compare the two captured listings and click the instruction that changed. The explanation waits until after the lab.'),
    WIDGET('cmemdisasm', id='cmem-disasm', title='Find the instruction that changed',
           about='Compare two captured objdump listings, from before and after one line of C changed, and find the instruction that changed. Recompiling belongs in See it for real.'),
    P('The only instruction that changed in the captured pair was the arithmetic at offset 14: `add` became `subs`. The surrounding stores, loads and the return stayed the same.'),
    P('The listing of `add` is too small for a call, a branch or a loop. Here is a short pair of functions compiled at `-O0` and linked, then listed with `objdump -d`. `sum_twice` calls `twice`, chooses a branch, and repeats a loop. A captured run of `sum_twice(3)` printed `12`.'),
    FILE('call.c', CALL_C),
    TEXT(CALL_DIS),
    P('Point at four shapes in that captured listing, and match each to the C. A **register use** is `ldr w8, [sp, #0x4]` at `10000049c`: the loop counter `i` is loaded from the frame into a register before the test. A **call** is `bl 0x100000460 <_twice>` at `1000004c4`: that is `twice(i)` in the body of `sum_twice`. A **branch** is `b.gt 0x1000004ec` at `1000004a8`: when `i <= n` fails, control leaves the `for`. The other conditional branch, `b.le` at `1000004b8`, is the compiled `if (i > 0)`. A **loop back** is `b 0x10000049c` at `1000004e8`: after `i++`, control jumps back to the test. The listing names registers. Treat those names as numbered stores. This chapter does not assign calling-convention roles to them.'),
    P('A finished executable is divided into regions. **Text** holds code. **Data** holds initialised globals. **bss** holds globals that start as zero and occupy no file bytes until load. The stack and the heap are not stored as sections of the file; the loader and the running program create them. [File Formats](#formats) names the executable formats. [P04](#itp-binary) later reads those files without running untrusted code. Symbols and sections make more sense once you have written the C that produced them.'),
    P('A struct layout is the same kind of reading, in data rather than in code. The capturing Mac printed this layout for `struct item { char label[8]; int count; }`:'),
    TEXT(LAYOUT_OUT),
    P('`label` starts at offset 0 and occupies 8 bytes. `count` starts at offset 8. `sizeof` of the struct is 12. There was no padding in this particular layout, because 8 is already a comfortable alignment for a 4-byte `int`. A different field order can insert padding. Print `offsetof` rather than guess.'),

    H2('Command reference', 'reference'),
    P('The cards below are for looking a command up. The sections above already said what each tool is for. Options are also called flags; that word appears here once.'),
    H3('Compile and sanitise', 'ref-compile'),
    CMD('clang', 'found-cmem', 'mac', 'Compile C, optionally with debug lines and sanitizers.', 'clang [options] file.c -o program', [
        'Without `-o`, the executable is named `a.out`. `-c` stops after the object file. `-E` stops after the preprocessor. `-g` writes debug information so that a sanitizer or debugger can name a line.',
        '`-Wall -Wextra` asks for warnings. Treat an uninitialised read or a returned stack address as a failed build in your own work.',
        '`-fsanitize=address` and `-fsanitize=undefined` instrument the program. Combine them with a comma when you want both.',
    ], flags=[
        ('-o name', 'write the executable to name'),
        ('-g', 'include debug information'),
        ('-c', 'compile only, produce a .o file'),
        ('-E', 'preprocess only'),
        ('-Wall -Wextra', 'enable common warnings'),
        ('-fsanitize=address', 'AddressSanitizer'),
        ('-fsanitize=undefined', 'UndefinedBehaviourSanitizer'),
        ('-O0', 'do not optimise; listings stay close to the source'),
    ], examples=[
        ('sh', 'Compile with AddressSanitizer and run', 'clang -g -fsanitize=address uaf.c -o uaf\n./uaf', UAF_ASAN),
    ], gotchas=[
        'On this Mac, AddressSanitizer does not support leak detection at exit. Count frees yourself.',
        'A sanitizer build is for testing. It is slower, and it is not the binary you ship.',
    ], see=['objdump', 'lldb']),
    H3('List machine code', 'ref-objdump'),
    CMD('objdump', 'found-cmem', 'mac', 'Disassemble an object file or executable.', 'objdump -d file.o', [
        '`-d` prints the instructions in the text section. Compile with `-c` first if you want a listing of one file without the startup code of a full executable.',
    ], flags=[('-d', 'disassemble executable sections')],
       examples=[('sh', 'Compile one function and list it', 'clang -O0 -g -c add.c && objdump -d add.o', ADD_DIS)],
       see=['clang']),
    H3('Stop on a crash', 'ref-lldb'),
    CMD('lldb', 'found-cmem', 'mac', 'Run a program under the debugger and print a backtrace when it stops.', 'lldb ./program', [
        'Inside `lldb`, `run` starts the program. A crash stops it. `bt` prints the frames. `quit` leaves the debugger. This is the smallest useful session. The operating-system chapter already explained how a breakpoint works.',
    ], examples=[
        ('sh', 'A null dereference stops in main', 'lldb -b -o run -o bt -o quit -- ./crash', LLDB_OUT),
    ], gotchas=['`lldb` cannot attach to Apple’s own programs without extra permission. Use your own binaries.'],
       see=['clang']),
    H3('Leaks, optional', 'ref-leaks'),
    CMD('leaks', 'found-cmem', 'mac', 'Ask the macOS leaks tool about a running or exiting process.', 'leaks --atExit -- ./program', [
        'AddressSanitizer is the preferred teaching tool for bad accesses. `leaks` is an optional note for forgotten blocks. On the capturing Mac, `leaks --atExit` refused to inspect the process because of security restrictions, and printed that the process was not debuggable. Prefer counting allocations against frees unless you already know that `leaks` works on your machine.',
    ], see=['clang']),

    H2('Common mistakes', 'common-mistakes'),
    P('These five mistakes appear in first C programs and in tired later ones. Each one compiles more often than it should.'),
    UL(
        '`scanf("%s", buf)` into a fixed buffer reads until whitespace and does not know the size of `buf`. Read a line with a bound, or use a width.',
        '`sizeof` on a pointer is the size of the pointer, not the size of the array it once named. Pass the length as a separate argument.',
        'Returning the address of a local gives the caller a pointer to a frame that no longer exists. Return a heap block the caller will free, or write into a buffer the caller owns.',
        'Calling `free` on a stack object, or on a pointer that has already been freed, is an invalid free or a double-free. Only free what `malloc`, `calloc` or `realloc` returned, and only once.',
        'A `char *` is not a string object. It may be unterminated, dangling, or pointing at a single character. The terminator and the lifetime are your promises.',
    ),
    P('When a report and a warning disagree with your memory of the last run, believe the report. Then fix one thing. The project at the end of the practice is that discipline applied to a short module.'),

    H2('Practice', 'practice'),
    P('The first two exercises stay in Python, so that the logic is clear before C syntax gets in the way. The thinking exercise reads a short C listing. The terminal exercise reads a captured sanitizer report. The checkpoint and the project close the chapter’s practice.'),
    EX('cmem-ex-swap', 'Model swap with indices', 'py',
       'Write `swap(values, i, j)` that exchanges the items at indices `i` and `j` in the list `values`, in place, and returns `values`. Do not build a second list. The C swap in this chapter writes through two addresses; here the indices play that part.',
       '''
       def swap(values, i, j):
           values[i], values[j] = values[j], values[i]
           return values
       ''',
       hints=['Read both items before you write either of them.', 'The starter writes one item over the other. What original value is then gone, and why does a later write need it?'],
       starter='def swap(values, i, j):\n    values[i] = values[j]\n    return values',
       check='assert swap([7, 19], 0, 1) == [19, 7]\nassert swap([1, 2, 3], 0, 2) == [3, 2, 1]\nassert swap([4], 0, 0) == [4]\nv = [9, 8, 7]\nassert swap(v, 1, 1) is v and v == [9, 8, 7]',
       why='A swap needs both original values. Writing one over the other without keeping a copy loses information, whether the names are indices or pointers.'),
    EX('cmem-ex-bounds', 'Copy with a length check', 'py',
       'Write `copy(dst, dst_len, src)`. `dst` is a list with room for `dst_len` items. Copy every item of `src` into the front of `dst`. If `src` is longer than `dst_len`, raise `ValueError` and do not write past the end. Return `dst`.',
       '''
       def copy(dst, dst_len, src):
           if len(src) > dst_len:
               raise ValueError("overrun")
           for i, item in enumerate(src):
               dst[i] = item
           return dst
       ''',
       hints=['Compare the length of `src` with `dst_len` before the loop.', 'Write only as many items as `src` holds, and never an index that `dst_len` does not allow.'],
       starter='def copy(dst, dst_len, src):\n    for i, item in enumerate(src):\n        dst[i] = item\n    return dst',
       check='d = [0, 0, 0]\nassert copy(d, 3, [7, 8]) == [7, 8, 0]\ntry:\n    copy([0, 0, 0], 3, [1, 2, 3, 4])\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError("ValueError expected")\nassert copy([1, 1], 2, []) == [1, 1]',
       why='A C copy that never asks for the destination length is the overrun in the bugs section. The check belongs before the first write.'),
    EX('cmem-ex-leak', 'Find the leak', 'think',
       ['Read this listing. One allocation is never freed. Name the allocation that leaks, and say which `free` is missing.',
        FILE('leaklist.c', LEAKLIST_C)],
       'The second `malloc`, the one that stores the characters of `"alpha"` in `n->line`, is never freed. `free(n)` returns the node and leaves the line allocated. The missing call is `free(n->line)` before `free(n)`.',
       hints=['Count the `malloc` calls, then count the `free` calls.', 'Freeing a struct does not free a pointer field inside it.'],
       starter='The allocation that leaks is …',
       why='A leak is often one pointer field away from a free that looks complete. Walk the owned pointers, not only the outer object.'),
    EX('cmem-ex-sanitizer', 'Read an ASan report', 'terminal',
       ['This AddressSanitizer report was captured from `copy.c`. Name the file and the line of the first frame that belongs to the program, and name the bug.',
        TEXT(COPY_ASAN)],
       'The first program frame is `fill copy.c:5`. The SUMMARY repeats `heap-buffer-overflow copy.c:5 in fill`. Line 5 is the `memcpy` that wrote 8 bytes into a 4-byte block.',
       hints=['Ignore frames that name the sanitizer runtime or `memcpy` itself until you have found a frame with your file name.', 'The SUMMARY line is a second copy of the same file and line.'],
       starter='# file:line and bug name',
       why='A report is a stack of frames. The first frame in your own source is the line that touched the bad address.'),
    CHECK('cmem-check', 'Check your understanding',
          Q('Where do a function’s ordinary locals live while the call lasts?',
            [('On the stack, in that call’s frame', True), ('On the heap, until `free`', False), ('Only in a file on disk', False)],
            'A call creates a frame. Returning removes it.'),
          Q('Who must call `free` for a block returned by `malloc`?',
            [('The owner of that block, exactly once, on every path', True), ('The operating system, when the function returns', False), ('The compiler, at the next semicolon', False)],
            'C does not collect heap blocks when a pointer goes out of scope.'),
          Q('What does AddressSanitizer do at the first bad access?',
            [('It stops the program and reports the file and line', True), ('It repairs the access and continues', False), ('It rewrites the source', False)],
            'The report names the bug and the first frame in your file.'),
          Q('Why can `sizeof` on a function parameter declared as `int a[4]` surprise you?',
            [('The parameter has decayed to a pointer, so `sizeof` is the pointer size', True), ('Arrays of four ints are always eight bytes', False), ('`sizeof` is not allowed in functions', False)],
            'Pass the length separately.'),
          Q('What does an `if` become in compiled form?',
            [('A test and a branch to one of two places', True), ('A second process', False), ('A heap allocation', False)],
            'A loop is a branch that jumps backwards.')),
    PROJECT('cmem-project', 'Mini allocator audit', 'intermediate', 40, ['C', 'sanitizers', 'ownership'],
            H3('Read the module'),
            P('Copy the module below. It is a short allocator of labelled items. List every bug you can see before you compile: bounds, lifetime, pairing of `malloc` and `free`. Do not fix anything yet.'),
            FILE('audit.c', AUDIT_C),
            P('A sanitizer run of the unfixed module stopped at the first overflow. The captured SUMMARY was `heap-buffer-overflow audit.c:14 in make`. Later bugs were still in the file; AddressSanitizer reports the first bad access.'),
            TEXT(AUDIT_ASAN),
            H3('Fix the bugs'),
            P('Repair the module. Give `label` a bound, refuse a source that does not fit, check `malloc` for `NULL`, and make every allocated block have exactly one `free` on every path. Do not leave a use-after-free or a double-free. Keep the program’s printed lines honest: a truncated or rejected label is better than a silent overrun.'),
            H3('Show a clean sanitizer run'),
            P('Compile the repaired module with `-g -fsanitize=address,undefined` and run it. Record the command and the output. The run should print the items and exit with status 0. If a report appears, match the first frame to a line and fix that line before you change anything else.')),

    H2('See it for real: compile, sanitise and list', 'real'),
    P('The labs used captured output so that the page works offline. Here you run the tools. Keep the files in a folder of their own. Start with the missing semicolon, then a clean program, then a sanitizer build.'),
    SH('''
    clang missing.c -o missing
    clang sizes.c -o sizes && ./sizes
    clang -g swap.c -o swap && ./swap
    clang -g -O0 stack.c -o stack && ./stack
    '''),
    P('Compile the argument-copy utility with both sanitizers. A short word should print. A long word should be refused by the length check, not by a sanitizer, because the program now checks first.'),
    FILE('copyarg.c', COPYARG_C),
    SH('''
    clang -g -fsanitize=address,undefined copyarg.c -o copyarg
    ./copyarg Dana
    ./copyarg AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
    '''),
    P('The captured runs printed `Dana` and then `too long`. Build a buggy file with `-fsanitize=address` and read the report as you did in the lab. Then list one function:'),
    SH('''
    clang -O0 -g -c add.c && objdump -d add.o
    clang -g crash.c -o crash && lldb -b -o run -o bt -o quit -- ./crash
    '''),
    P('Optional foreshadowing for static analysis: compile a small program twice, once with `-g` and once with symbols stripped (`strip`), and compare `nm` or `objdump` on the two binaries. The code still runs. The names that made a listing readable are gone. That is the world [P04](#itp-binary) enters, without running untrusted code.'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('You can now compile a small C program, honour a pointer, draw a frame, pair `malloc` with `free`, and read the first useful lines of a sanitizer report or a listing. Next: [How Networks Work](#networks) follows bytes from one machine to another. Later, [Memory Safety](#sec-memory) uses the same stack and heap for attack and defence, and a reverse-engineering chapter can name the registers on each machine after you have already recognised a call, a branch and a loop.'),
]

CHAPTER = chapter('c-memory', 'C and Memory: Addresses You Must Honour',
                  'Compile C, follow pointers, frames and the heap, and read a sanitizer report or a listing well enough to find the faulty line.',
                  'os-internals', 175,
                  ['Compile and run a small C program with clang, and read a crash or sanitizer report to the faulty line',
                   'Explain a pointer, how it differs from an integer, and why a bad dereference is undefined behaviour',
                   'Draw locals on the stack, a call as a frame, and malloc and free on the heap',
                   'Name a register as a small store inside the CPU, follow a call and its return, and recognise a branch and a loop',
                   'Spot buffer overrun, use-after-free, double-free, leak and uninitialised read, and fix them with bounds and pairing',
                   'Run AddressSanitizer and UndefinedBehaviourSanitizer and interpret the first report',
                   'Read a disassembly listing and a struct layout well enough to follow later static analysis'],
                  blocks,
                  [('pointer', 'a value that holds the address of an object of a given type'),
                   ('dereference', 'naming the object that lives at the address a pointer holds'),
                   ('undefined behaviour', 'a program action for which the language sets no requirement, so a compiler may assume it never happens'),
                   ('stack frame', 'the part of the stack that belongs to one function call'),
                   ('register', 'a small store inside the CPU, where a value in use may sit'),
                   ('heap (memory)', 'the region used for blocks whose lifetime is not tied to one call'),
                   ('AddressSanitizer', 'a compiler option that stops a program at the first bad memory access and names the line'),
                   ('UndefinedBehaviourSanitizer', 'a compiler option that reports operations such as signed overflow')],
                  level='intermediate', part='found', file='036a-c-memory.gm',
                  needs=['os-internals', 'formats', 'py-errors'],
                  summary=['C leaves addresses visible. A pointer holds an address; dereferencing a bad pointer is undefined behaviour.',
                           'A call creates a stack frame for its locals and its return. Nested calls pile frames up, and returning removes them.',
                           'A register is a small store inside the CPU. An if becomes a branch, and a loop becomes a jump backwards.',
                           'malloc asks the heap for a block. Every such block needs exactly one free on every path that still owns it.',
                           'AddressSanitizer stops at the first bad access and names the line. UndefinedBehaviourSanitizer reports operations such as signed overflow.',
                           'A listing shows register uses, calls, branches and loops. Match each shape to the C line that produced it.'])
