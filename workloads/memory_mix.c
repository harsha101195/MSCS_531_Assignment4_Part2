#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define N (1 << 20)

int main(void) {
    uint32_t *arr = (uint32_t *)malloc(sizeof(uint32_t) * N);
    if (!arr) {
        return 1;
    }

    for (uint32_t i = 0; i < N; ++i) {
        arr[i] = i * 2654435761u;
    }

    volatile uint64_t sum = 0;
    for (int pass = 0; pass < 16; ++pass) {
        for (uint32_t i = 0; i < N; i += 16) {
            sum += arr[(i * 17u + pass) & (N - 1)];
        }
    }

    printf("memory_mix done: %llu\n", (unsigned long long)sum);
    free(arr);
    return 0;
}
