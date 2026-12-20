# This file contains intentional errors for testing the workflow.

def add_numbers(a, b):
    return a + b

# Intentional division by zero error

def buggy_function():
    print("This function has a bug")
    unused_var = 42  # Unused variable
    return 1 / 0  # Intentional error

# This bare except is for testing linting
try:
    buggy_function()
except:
    pass

if __name__ == '__main__':
    print(add_numbers(5, 10))
    buggy_function()