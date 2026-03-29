#include <stdint.h>
#include <stdio.h>

int main(void) {
    volatile uint64_t a = 1, b = 2, c = 3, d = 4;
    volatile uint64_t e = 5, f = 6, g = 7, h = 8;

    for (int i = 0; i < 4000000; ++i) {
        a = a * 3 + 1;
        b = b * 5 + 7;
        c = c * 11 + 13;
        d = d * 17 + 19;
        e = e + a;
        f = f + b;
        g = g + c;
        h = h + d;
    }

    printf("ilp_mix done: %llu\n",
           (unsigned long long)(a + b + c + d + e + f + g + h));
    return 0;
}
