#include <stack.h>
#include <stdio.h>

int main() {
    Stack* s = NULL;
    int ok;

    printf("[*] Creating stack...\n");
    create_stack(&s);
    print_stack(s);

    printf("[*] Pushing 5 elements onto the stack: 2345, 432, -95, -456476, 123\n");
    push(s, 2345);
    push(s, 432);
    push(s, -95);
    push(s, -456476);
    push(s, 123);
    print_stack(s);

    printf("[*] Popping 2 elements from the stack...\n");
    pop(s, &ok);
    pop(s, &ok);
    print_stack(s);

    printf("[*] Clearing the stack...\n");
    clear(s);
    print_stack(s);

    printf("[*] Freeing stack memory...\n");
    free_stack(s);

    printf("\n[*] Program finished successfully!\n");

    return 0;
}