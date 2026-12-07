from flask import Blueprint, render_template, request

from others.stack import Stack

stack_project = Blueprint('stack_project', __name__)


@stack_project.route('/works/stack', methods=['GET', 'POST'])
def stack_tool():
    values = request.form.getlist('items')
    value = request.form.get('value', '')
    message = None

    if request.method == 'POST':
        action = request.form.get('action')
        stack = Stack()
        for item in reversed(values):
            stack.push(item)

        if action == 'push':
            new_value = value.strip()
            if not new_value:
                message = 'Enter a value to push onto the stack.'
            else:
                stack.push(new_value)
                message = f'Pushed "{new_value}" onto the stack.'
        elif action == 'pop':
            popped_value = stack.pop()
            message = (
                f'Popped "{popped_value}" from the stack.'
                if popped_value is not None
                else 'The stack is empty; nothing to pop.'
            )
        elif action == 'peek':
            top_value = stack.peek()
            message = (
                f'Top of stack: "{top_value}".'
                if top_value is not None
                else 'The stack is empty.'
            )
        elif action == 'clear':
            stack = Stack()
            message = 'The stack has been cleared.'

        values = stack.to_list()

    return render_template(
        'stack.html',
        items=values,
        value=value,
        message=message,
    )
