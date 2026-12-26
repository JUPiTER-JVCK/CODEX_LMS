#include <stdio.h>

int main(void) {
    static const unsigned char stored[] = {
        0x69, 0x66, 0x6d, 0x6d, 0x70, 0x21, 0x67, 0x73, 0x70,
        0x6e, 0x21, 0x75, 0x69, 0x66, 0x21, 0x63, 0x70, 0x70,
        0x6c, 0x00
    };
    char greeting[sizeof stored];
    unsigned int i;

    for (i = 0; i < sizeof stored; i++) {
        if (stored[i] == 0) {
            greeting[i] = 0;
        } else {
            greeting[i] = (char)(stored[i] - 1);
        }
    }
    printf("%s\n", greeting);
    return 0;
}
