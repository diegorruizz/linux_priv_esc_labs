#include <stdio.h>
#include <stdlib.h>

int main() {
    printf("[*] Network Information Tool\n\n");

    printf("[*] Network interfaces:\n");
    system("ip link");

    printf("\n[*] IP addresses:\n");
    system("ip addr");

    printf("\n[*] Network scan complete.\n");
    return 0;
}
