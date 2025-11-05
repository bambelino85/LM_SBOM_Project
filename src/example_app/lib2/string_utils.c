#include "string_utils.h"
#include "../lib1/math_utils.h"

size_t string_length(const char* str) {
    size_t len = 0;
    while (str[len] != '\0') {
        len++;
    }
    return len;
}

void string_copy(char* dest, const char* src) {
    size_t i = 0;
    while (src[i] != '\0') {
        dest[i] = src[i];
        i++;
    }
    dest[i] = '\0';
}

int calculate_sum(int a, int b) {
    return add(a, b);
}
