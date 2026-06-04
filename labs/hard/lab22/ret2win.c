#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

void secret() {
    printf("\n\n################################\n");
    printf("### ENTERING SECRET FUNCTION ###\n");
    printf("################################\n\n");
    system("/bin/bash");
}

void vulnerable_code() {
    char buffer[64];
    printf("Input: ");
    read(0, buffer, 128);
}

int main() {
    setvbuf(stdout, NULL, _IONBF, 0);
    vulnerable_code();
    printf("\nProgram finished successfully!\n");
    return 0;
}
