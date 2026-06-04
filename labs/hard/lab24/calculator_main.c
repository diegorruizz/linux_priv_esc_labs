#include <calculator.h>
#include <stdio.h>

int main(void) {
    printf("Add: %.2f\n", calc_add(5, 3));
    printf("Sub: %.2f\n", calc_sub(5, 3));
    printf("Mul: %.2f\n", calc_mul(5, 3));
    printf("Div: %.2f\n", calc_div(10, 2));
    printf("Pow: %.2f\n", calc_pow(2, 3));

    return 0;
}
