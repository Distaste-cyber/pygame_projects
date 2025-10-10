def is_operator(c):
    return c in ['+', '-', '*', '/', '^']

def precedence(c):
    if c == '^':
        return 3
    if c in ['*', '/']:
        return 2
    if c in ['+', '-']:
        return 1
    return 0

def infix_to_postfix(infix):
    stack = []
    postfix = ""

    for c in infix:
        if c.isalnum():
            postfix += c
        elif c == '(':
            stack.append(c)
        elif c == ')':
            while stack and stack[-1] != '(':
                postfix += stack.pop()
            stack.pop() 
        elif is_operator(c):
            while stack and precedence(stack[-1]) >= precedence(c):
                postfix += stack.pop()
            stack.append(c)

    while stack:
        postfix += stack.pop()

    return postfix

def is_valid_postfix(expr):
    stack_depth = 0

    for c in expr:
        if c.isalnum():
            stack_depth += 1
        elif is_operator(c):
            if stack_depth < 2:
                return False
            stack_depth -= 1
        else:
            return False
    
    return stack_depth == 1


if __name__ == "__main__":
    expr = "AB+C*"
    print(is_valid_postfix(expr))