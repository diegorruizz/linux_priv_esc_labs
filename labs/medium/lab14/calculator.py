#!/usr/bin/env python3

def main():
    try:
        expression = input("Insert a mathematical expression { example: 1 + (2 * 3) / 4 - 5 }: ")
        result = eval(expression)
        print(f"\nResult = {result}")
    except:
        print("\nInvalid mathematical expression")

if __name__ == "__main__":
    main()
