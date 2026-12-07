from flask import Blueprint, render_template, request

from others.binary_tree import BinaryTree


binary_tree_project = Blueprint('binary_tree_project', __name__)


def parse_integer(value, field_name):
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f'{field_name} must be an integer.') from exc


@binary_tree_project.route('/works/binary-tree', methods=['GET', 'POST'])
def binary_tree_tool():
    raw_values = request.form.getlist('values')
    value = request.form.get('value', '')
    search_value = request.form.get('search_value', '')
    message = None
    error = None
    traversal_name = None
    traversal_values = None

    tree = BinaryTree()
    values = []

    try:
        for raw_value in raw_values:
            parsed_value = parse_integer(raw_value, 'Tree values')
            tree.insert(parsed_value)
            values.append(parsed_value)

        if request.method == 'POST':
            action = request.form.get('action')
            if action == 'insert':
                new_value = parse_integer(value.strip(), 'Value')
                tree.insert(new_value)
                values.append(new_value)
                message = f'Inserted {new_value} into the tree.'
            elif action == 'delete':
                target = parse_integer(value.strip(), 'Value')
                if tree.search(target) is None:
                    message = f'{target} was not found in the tree.'
                else:
                    tree.root = tree.delete_node(tree.root, target)
                    values = tree.preorder()
                    message = f'Deleted {target} from the tree.'
            elif action == 'search':
                target = parse_integer(search_value.strip(), 'Search value')
                message = (
                    f'{target} was found in the tree.'
                    if tree.search(target)
                    else f'{target} was not found in the tree.'
                )
            elif action in ('inorder', 'preorder', 'postorder'):
                traversal_name = action.title()
                traversal_values = getattr(tree, action)()
            elif action == 'clear':
                tree = BinaryTree()
                values = []
                message = 'The tree has been cleared.'
    except ValueError as exc:
        error = str(exc)

    return render_template(
        'binary_tree.html',
        items=values,
        value=value,
        search_value=search_value,
        tree=tree.to_dict(),
        message=message,
        error=error,
        traversal_name=traversal_name,
        traversal_values=traversal_values,
    )
