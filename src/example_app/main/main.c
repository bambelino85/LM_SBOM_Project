#include <stdio.h>
#include "../lib1/math_utils.h"
#include "../lib2/string_utils.h"

int main(int argc, char* argv[]) {
    printf("Example C Application with Custom Components\n");
    printf("=============================================\n\n");
    
    int a = 10;
    int b = 5;
    
    printf("Math operations (using lib1):\n");
    printf("  %d + %d = %d\n", a, b, add(a, b));
    printf("  %d * %d = %d\n", a, b, multiply(a, b));
    
    printf("\nString operations (using lib2):\n");
    const char* test_str = "Hello SBOM!";
    printf("  Length of '%s' = %zu\n", test_str, string_length(test_str));
    
    printf("\nMulti-level dependency (lib2 uses lib1):\n");
    printf("  calculate_sum(%d, %d) = %d\n", a, b, calculate_sum(a, b));
    
    printf("\n✓ Application demonstrates:\n");
    printf("  - 3 custom components (main, lib1, lib2)\n");
    printf("  - 2 levels of dependencies (main->lib2->lib1)\n");
    printf("  - Ready for SBOM generation!\n");
    
    return 0;
}
