#include <stdio.h>
#include <unistd.h>

int main(int argc, char **argv) {
    if (argc != 2) {
        printf("Usage: %s <file>\n", argv[0]);
        return 1;
    }

    const char *path = argv[1];

    if (access(path, R_OK) == 0) {
        FILE *f = fopen(path, "r");

        if (f) {
            printf("==============================================\n");
            printf("                 FILE VIEWER                  \n");
            printf("==============================================\n\n");

            char buf[500];
            int line = 1;
            while (fgets(buf, sizeof(buf), f) != NULL) {
                printf("[%4d] %s", line++, buf);
            }

            printf("\n==============================================\n");
            printf("  Total lines: %d\n", line - 1);
            printf("==============================================\n");

            fclose(f);
        }
    } else {
        fprintf(stderr, "==============================================\n");
        fprintf(stderr, "              PERMISSION DENIED!              \n");
        fprintf(stderr, "==============================================\n");

        return 1;
    }

    return 0;
}
