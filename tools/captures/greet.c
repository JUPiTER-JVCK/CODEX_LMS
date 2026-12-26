#include <stdio.h>

int add(int a, int b) { return a + b; }

int larger(int a, int b) {
    if (a > b) return a;
    return b;
}

int loop_total(int start, int count) {
    int total = start;
    int i = 0;
    while (i < count) {
        total += i;
        i += 1;
    }
    return total;
}

int main(void) {
    const char *greeting = "hello from the book";
    printf("n=%d s=%s\n", 7, greeting);
    return loop_total(0, 5) + larger(2, 4) + add(0, 0);
}
