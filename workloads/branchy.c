#include <stdint.h>
#include <stdio.h>

static uint32_t lcg(uint32_t *state) {
    *state = (*state * 1664525u) + 1013904223u;
    return *state;
}

int main(void) {
    volatile uint64_t taken = 0;
    volatile uint64_t not_taken = 0;
    uint32_t state = 123456789u;

    for (int i = 0; i < 2000000; ++i) {
        uint32_t x = lcg(&state);
        if ((x ^ (x >> 7) ^ (x >> 13)) & 1u) {
            taken += (uint64_t)(x & 0xFFu);
        } else {
            not_taken += (uint64_t)((x >> 8) & 0xFFu);
        }
    }

    printf("branchy done: %llu %llu\n",
           (unsigned long long)taken,
           (unsigned long long)not_taken);
    return 0;
}
