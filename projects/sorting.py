import time

from flask import Blueprint, render_template, request


sorting_project = Blueprint('sorting_project', __name__)


MAX_VALUES = 500
MAX_VISUAL_VALUES = 50


def _record_step(steps, values, active, message):
    if steps is not None:
        steps.append({
            'values': values.copy(),
            'active': active,
            'message': message,
        })


def bubble_sort(values, steps=None):
    for end in range(len(values) - 1, 0, -1):
        swapped = False
        for index in range(end):
            _record_step(
                steps, values, [index, index + 1],
                f'Compare {values[index]} and {values[index + 1]}.',
            )
            if values[index] > values[index + 1]:
                values[index], values[index + 1] = values[index + 1], values[index]
                swapped = True
                _record_step(
                    steps, values, [index, index + 1],
                    f'Swap them: {values[index]} and {values[index + 1]}.',
                )
        if not swapped:
            break


def selection_sort(values, steps=None):
    for index in range(len(values) - 1):
        min_index = index
        for candidate in range(index + 1, len(values)):
            _record_step(
                steps, values, [min_index, candidate],
                f'Compare {values[min_index]} with {values[candidate]}.',
            )
            if values[candidate] < values[min_index]:
                min_index = candidate
                _record_step(
                    steps, values, [index, min_index],
                    f'{values[min_index]} is the smallest value found so far.',
                )
        values[index], values[min_index] = values[min_index], values[index]
        _record_step(
            steps, values, [index, min_index],
            f'Place the smallest remaining value, {values[index]}, at index {index}.',
        )


def insertion_sort(values, steps=None):
    for index in range(1, len(values)):
        saved = values[index]
        position = index
        _record_step(
            steps, values, [index],
            f'Take {saved} and find where it belongs in the sorted portion.',
        )
        while position > 0 and values[position - 1] > saved:
            _record_step(
                steps, values, [position - 1, position],
                f'{values[position - 1]} is larger than {saved}; shift it right.',
            )
            values[position] = values[position - 1]
            position -= 1
            _record_step(
                steps, values, [position, position + 1],
                f'Shift {values[position + 1]} one position to the right.',
            )
        values[position] = saved
        _record_step(
            steps, values, [position],
            f'Insert {saved} at index {position}.',
        )


def quick_sort(values, steps=None):
    def sort_range(first, last):
        while first < last:
            pivot = values[first + (last - first) // 2]
            lower = first
            current = first
            upper = last
            while current <= upper:
                _record_step(
                    steps, values, [current],
                    f'Compare {values[current]} with pivot {pivot}.',
                )
                if values[current] < pivot:
                    values[lower], values[current] = values[current], values[lower]
                    _record_step(
                        steps, values, [lower, current],
                        f'Move {values[lower]} to the left of the pivot.',
                    )
                    lower += 1
                    current += 1
                elif values[current] > pivot:
                    values[current], values[upper] = values[upper], values[current]
                    _record_step(
                        steps, values, [current, upper],
                        f'Move {values[upper]} to the right of the pivot.',
                    )
                    upper -= 1
                else:
                    current += 1

            _record_step(
                steps, values, [lower, upper],
                f'Pivot {pivot} is in its correct partition.',
            )
            if lower - first < last - upper:
                sort_range(first, lower - 1)
                first = upper + 1
            else:
                sort_range(upper + 1, last)
                last = lower - 1

    sort_range(0, len(values) - 1)


def heap_sort(values, steps=None):
    def sift_down(root, end):
        while 2 * root + 1 <= end:
            child = 2 * root + 1
            if child + 1 <= end and values[child] < values[child + 1]:
                child += 1
            _record_step(
                steps, values, [root, child],
                f'Compare parent {values[root]} with child {values[child]}.',
            )
            if values[root] >= values[child]:
                break
            values[root], values[child] = values[child], values[root]
            _record_step(
                steps, values, [root, child],
                f'Swap {values[root]} and {values[child]} to maintain the heap.',
            )
            root = child

    last = len(values) - 1
    for root in range((last - 1) // 2, -1, -1):
        sift_down(root, last)
    for end in range(last, 0, -1):
        values[0], values[end] = values[end], values[0]
        _record_step(
            steps, values, [0, end],
            f'Move the largest remaining value, {values[end]}, into its final position.',
        )
        sift_down(0, end - 1)


def merge_sort(values, steps=None):
    helper = [0] * len(values)

    def sort_range(first, last):
        if first >= last:
            return
        middle = first + (last - first) // 2
        sort_range(first, middle)
        sort_range(middle + 1, last)

        left = first
        right = middle + 1
        target = first
        while left <= middle and right <= last:
            if values[left] <= values[right]:
                helper[target] = values[left]
                left += 1
            else:
                helper[target] = values[right]
                right += 1
            target += 1
        while left <= middle:
            helper[target] = values[left]
            left += 1
            target += 1
        while right <= last:
            helper[target] = values[right]
            right += 1
            target += 1
        values[first:last + 1] = helper[first:last + 1]
        _record_step(
            steps, values, list(range(first, last + 1)),
            f'Merge the sorted sections from index {first} to {last}.',
        )

    sort_range(0, len(values) - 1)


SORT_ALGORITHMS = {
    'bubble': ('Bubble', bubble_sort),
    'selection': ('Selection', selection_sort),
    'insertion': ('Insertion', insertion_sort),
    'quick': ('Quick', quick_sort),
    'heap': ('Heap', heap_sort),
    'merge': ('Merge', merge_sort),
}


@sorting_project.route('/works/sorting', methods=['GET', 'POST'])
def sorting_tool():
    values_text = '17, 4, 29, 1, 23, 8, 14, 30, 6, 19, 2, 26, 11, 5, 21, 9, 28, 13, 3, 25, 16, 7, 20, 12, 27, 10, 24, 15, 22, 18'
    sort_type = 'quick'
    sorted_values = None
    visualization_values = [17, 4, 29, 1, 23, 8, 14, 30, 6, 19, 2, 26, 11, 5, 21, 9, 28, 13, 3, 25, 16, 7, 20, 12, 27, 10, 24, 15, 22, 18]
    steps = []
    animation_available = False
    execution_time = None
    error = None

    if request.method == 'POST':
        values_text = request.form.get('values', '').strip()
        sort_type = request.form.get('sort_type', 'quick')
        try:
            if not values_text:
                raise ValueError
            parts = values_text.split(',')
            if len(parts) > MAX_VALUES or any(not part.strip() for part in parts):
                raise ValueError
            values = [int(part.strip()) for part in parts]
            if sort_type not in SORT_ALGORITHMS:
                raise ValueError

            visualization_values = values.copy()
            sorted_values = values.copy()
            trace = [] if len(values) <= MAX_VISUAL_VALUES else None
            started = time.perf_counter()
            SORT_ALGORITHMS[sort_type][1](sorted_values, trace)
            execution_time = (time.perf_counter() - started) * 1000
            if trace is not None:
                _record_step(trace, sorted_values, [], 'Sort complete.')
                steps = trace
                animation_available = True
            else:
                visualization_values = sorted_values
        except ValueError:
            error = f'Enter 1 to {MAX_VALUES} comma-separated integers and choose a valid sort.'

    return render_template(
        'sorting.html',
        algorithms=SORT_ALGORITHMS,
        values_text=values_text,
        sort_type=sort_type,
        visualization_values=visualization_values,
        steps=steps,
        animation_available=animation_available,
        max_visual_values=MAX_VISUAL_VALUES,
        sorted_values=sorted_values,
        execution_time=execution_time,
        error=error,
    )
