#ifndef STACK_H
#define STACK_H

typedef struct Stack Stack;

void create_stack(Stack **stack);

void push(Stack *stack, int elem);

int pop(Stack *stack, int *ok);

void clear(Stack *stack);

void print_stack(Stack *stack);

void free_stack(Stack *stack);

#endif
