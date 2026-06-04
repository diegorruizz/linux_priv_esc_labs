#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main() {
    if (setuid(0) < 0) {
        perror("setuid");
        return 1;
    }

    printf("[*] System Information Utility\n\n");

    printf("[*] Architecture:\n");
    system("uname -m");

    printf("\n[*] Kernel version:\n");
    system("uname -r");

    printf("\n[*] Disk usage:\n");
    system("df -h");

    printf("\n[*] System scan complete.\n");
    return 0;
}
