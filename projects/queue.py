from flask import Blueprint, render_template, request

from others.queue_data_structure import Queue

queue_project = Blueprint('queue_project', __name__)


@queue_project.route('/works/queue', methods=['GET', 'POST'])
def queue_tool():
    values = request.form.getlist('items')
    value = request.form.get('value', '')
    message = None

    if request.method == 'POST':
        action = request.form.get('action')
        queue = Queue()
        for item in values:
            queue.enqueue_rear(item)

        if action in ('enqueue', 'enqueue_front', 'enqueue_rear'):
            new_value = value.strip()
            if not new_value:
                message = 'Enter a value to add to the queue.'
            elif action == 'enqueue_front':
                queue.enqueue_front(new_value)
                message = f'Enqueued "{new_value}" at the front of the queue.'
            else:
                queue.enqueue_rear(new_value)
                message = f'Enqueued "{new_value}" at the rear of the queue.'
        elif action in ('dequeue', 'dequeue_front', 'dequeue_rear'):
            dequeued_value = (
                queue.dequeue_front()
                if action != 'dequeue_rear'
                else queue.dequeue_rear()
            )
            end = 'rear' if action == 'dequeue_rear' else 'front'
            message = (
                f'Dequeued "{dequeued_value}" from the {end} of the queue.'
                if dequeued_value is not None
                else 'The queue is empty; nothing to dequeue.'
            )
        elif action in ('peek', 'peek_front', 'peek_rear'):
            end = 'rear' if action == 'peek_rear' else 'front'
            end_value = queue.peek_rear() if action == 'peek_rear' else queue.peek_front()
            message = (
                f'{end.title()} of queue: "{end_value}".'
                if end_value is not None
                else 'The queue is empty.'
            )
        elif action == 'clear':
            queue = Queue()
            message = 'The queue has been cleared.'

        values = queue.to_list()

    return render_template(
        'queue.html',
        items=values,
        value=value,
        message=message,
    )
