#include "calculator.h"

#include <stdio.h>
#include <stdlib.h>

double calc_add(double a, double b) { return a + b; }

double calc_sub(double a, double b) { return a - b; }

double calc_mul(double a, double b) { return a * b; }

double calc_div(double numerator, double denominator) {
    if (denominator == 0.0) {
        fprintf(stderr, "Error: division by zero is not allowed.\n");
        exit(EXIT_FAILURE);
    }

    return numerator / denominator;
}

double calc_pow(double base, int exponent) {
    if (base == 0.0 && exponent == 0) {
        fprintf(stderr, "Error: 0^0 is undefined.\n");
        exit(EXIT_FAILURE);
    }

    if (exponent == 0) {
        return 1.0;
    }

    int negative_exponent = (exponent < 0);

    if (negative_exponent) {
        exponent = -exponent;
    }

    double result = 1.0;

    for (int i = 0; i < exponent; i++) {
        result *= base;
    }

    if (negative_exponent) {
        return 1.0 / result;
    }

    return result;
}
