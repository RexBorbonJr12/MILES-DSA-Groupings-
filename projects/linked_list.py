from flask import Blueprint, render_template, request

from others.linked_list import LinkedList

linked_list_project = Blueprint('linked_list_project', __name__)


@linked_list_project.route('/works/linked-list', methods=['GET', 'POST'])
def linked_list_tool():
    values = request.form.getlist('items')
    value = request.form.get('value', '')
    search_value = request.form.get('search_value', '')
    message = None

    if request.method == 'POST':
        action = request.form.get('action')
        linked_list = LinkedList()
        for item in values:
            linked_list.insert_at_end(item)

        if action in ('insert_beginning', 'insert_end'):
            new_value = value.strip()
            if not new_value:
                message = 'Enter a value to add to the linked list.'
            elif action == 'insert_beginning':
                linked_list.insert_at_beginning(new_value)
                message = f'Added "{new_value}" to the beginning.'
            else:
                linked_list.insert_at_end(new_value)
                message = f'Added "{new_value}" to the end.'
        elif action == 'search':
            search_value = search_value.strip()
            if not search_value:
                message = 'Enter a value to search for.'
            elif linked_list.search(search_value):
                message = f'"{search_value}" was found in the linked list.'
            else:
                message = f'"{search_value}" was not found in the linked list.'
        elif action == 'clear':
            linked_list = LinkedList()
            message = 'The linked list has been cleared.'

        values = linked_list.to_list()

    return render_template(
        'linked_list.html',
        items=values,
        value=value,
        search_value=search_value,
        message=message,
    )
