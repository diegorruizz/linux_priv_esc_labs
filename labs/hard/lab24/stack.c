#include "stack.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct Node {
    int elem;
    struct Node* next;
} Node;

typedef struct Stack {
    Node* top;
    int size;
} Stack;

void create_stack(Stack** stack) {
    *stack = malloc(sizeof(Stack));
    if (*stack == NULL) {
        exit(1);
    }
    (*stack)->top = NULL;
    (*stack)->size = 0;
}

void push(Stack* stack, int elem) {
    Node* nuevo = malloc(sizeof(Node));
    if (nuevo == NULL) {
        exit(1);
    }

    nuevo->elem = elem;
    nuevo->next = stack->top;
    stack->top = nuevo;
    stack->size++;
}

int pop(Stack* stack, int* ok) {
    if (stack->size == 0) {
        *ok = 0;
        return 0;
    }

    Node* aux = stack->top;
    int value = aux->elem;

    stack->top = aux->next;
    stack->size--;

    free(aux);

    *ok = 1;
    return value;
}

void clear(Stack* stack) {
    while (stack->top != NULL) {
        Node* aux = stack->top;
        stack->top = aux->next;
        free(aux);
    }
    stack->size = 0;
}

void print_stack(Stack* stack) {
    printf("\n[ ");

    if (stack->size == 0) {
        printf("EMPTY STACK ]\nSIZE = 0\n\n");
        return;
    }

    int size = stack->size;
    int* buffer = malloc(sizeof(int) * size);

    Node* ptr = stack->top;

    for (int i = 0; i < size; i++) {
        buffer[i] = ptr->elem;
        ptr = ptr->next;
    }

    for (int i = size - 1; i >= 0; i--) {
        printf("%d", buffer[i]);
        if (i != 0) printf(", ");
    }

    free(buffer);

    printf(" ]\n");
    printf("SIZE = %d\n\n", size);
}

void free_stack(Stack* stack) {
    clear(stack);
    free(stack);
}
