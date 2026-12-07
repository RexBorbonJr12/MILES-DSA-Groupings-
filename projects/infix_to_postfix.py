import re

from flask import Blueprint, render_template, request


infix_to_postfix_project = Blueprint('infix_to_postfix_project', __name__)

MAX_EXPRESSION_LENGTH = 300
TOKEN_PATTERN = re.compile(r'\d+(?:\.\d*)?|[A-Za-z_][A-Za-z0-9_]*|[()+\-*/^]')
PRECEDENCE = {
    '+': 1,
    '-': 1,
    '*': 2,
    '/': 2,
    'NEG': 3,
    'POS': 3,
    '^': 4,
}


def infix_to_postfix(expression):
    if not expression.strip():
        raise ValueError('Enter an infix expression to convert.')
    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise ValueError(f'Expressions must be {MAX_EXPRESSION_LENGTH} characters or fewer.')

    tokens = []
    position = 0
    while position < len(expression):
        if expression[position].isspace():
            position += 1
            continue
        match = TOKEN_PATTERN.match(expression, position)
        if match is None:
            raise ValueError(f"Unsupported character: {expression[position]}")
        tokens.append(match.group())
        position = match.end()

    output = []
    operators = []
    expecting_operand = True

    for token in tokens:
        if token[0].isalnum() or token[0] == '_':
            if not expecting_operand:
                raise ValueError('Add an operator between operands.')
            output.append(token)
            expecting_operand = False
        elif token == '(':
            if not expecting_operand:
                raise ValueError("Add an operator before '('.")
            operators.append(token)
        elif token == ')':
            if expecting_operand:
                raise ValueError('A closing parenthesis cannot follow an operator or empty group.')
            while operators and operators[-1] != '(':
                output.append(operators.pop())
            if not operators:
                raise ValueError('The expression has an unmatched closing parenthesis.')
            operators.pop()
            expecting_operand = False
        elif expecting_operand:
            if token not in ('+', '-'):
                raise ValueError(f"Operator '{token}' needs a left operand.")
            operators.append('POS' if token == '+' else 'NEG')
        else:
            while operators and operators[-1] in PRECEDENCE:
                top = operators[-1]
                should_pop = (
                    PRECEDENCE[top] > PRECEDENCE[token]
                    or (
                        PRECEDENCE[top] == PRECEDENCE[token]
                        and token != '^'
                    )
                )
                if not should_pop:
                    break
                output.append(operators.pop())
            operators.append(token)
            expecting_operand = True

    if expecting_operand:
        raise ValueError('The expression ends before an operand.')

    while operators:
        operator = operators.pop()
        if operator == '(':
            raise ValueError('The expression has an unmatched opening parenthesis.')
        output.append(operator)

    postfix_tokens = [
        {'NEG': 'NEG', 'POS': 'POS'}.get(token, token)
        for token in output
    ]
    return ' '.join(postfix_tokens)


@infix_to_postfix_project.route('/works/infix-to-postfix', methods=['GET', 'POST'])
def infix_to_postfix_tool():
    expression = 'A + B * C'
    postfix_expression = None
    error = None

    if request.method == 'POST':
        expression = request.form.get('expression', '')
        try:
            postfix_expression = infix_to_postfix(expression)
        except ValueError as exc:
            error = str(exc)

    return render_template(
        'infix_to_postfix.html',
        expression=expression,
        postfix_expression=postfix_expression,
        error=error,
    )
