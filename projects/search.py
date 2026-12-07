import math
import time

from flask import Blueprint, render_template, request


search_project = Blueprint('search_project', __name__)


def linear_search(arr, target):
    for index, value in enumerate(arr):
        if value == target:
            return index
    return -1


def binary_search(arr, target):
    low = 0
    high = len(arr) - 1
    while low <= high:
        mid = low + (high - low) // 2
        if arr[mid] == target:
            return mid
        if arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def ternary_search(arr, target, left=0, right=None):
    if right is None:
        right = len(arr) - 1
    while left <= right:
        third = (right - left) // 3
        mid1 = left + third
        mid2 = right - third
        if arr[mid1] == target:
            return mid1
        if arr[mid2] == target:
            return mid2
        if target < arr[mid1]:
            right = mid1 - 1
        elif target > arr[mid2]:
            left = mid2 + 1
        else:
            left = mid1 + 1
            right = mid2 - 1
    return -1


def jump_search(arr, target):
    length = len(arr)
    if length == 0:
        return -1
    jump = int(math.sqrt(length))
    if jump == 0:
        return -1
    previous = 0
    block = jump
    while previous < length and arr[min(block, length) - 1] < target:
        previous = block
        block += jump
        if previous >= length:
            return -1
    for index in range(previous, min(block, length)):
        if arr[index] == target:
            return index
    return -1


def interpolation_search(arr, target):
    low = 0
    high = len(arr) - 1
    while low <= high and arr[low] <= target <= arr[high]:
        if low == high:
            return low if arr[low] == target else -1
        value_range = arr[high] - arr[low]
        if value_range == 0:
            return low if arr[low] == target else -1
        position = low + ((target - arr[low]) * (high - low)) // value_range
        position = max(low, min(position, high))
        if arr[position] == target:
            return position
        if arr[position] < target:
            low = position + 1
        else:
            high = position - 1
    return -1


def exponential_search(arr, target):
    if not arr:
        return -1
    if arr[0] == target:
        return 0
    bound = 1
    while bound < len(arr) and arr[bound] <= target:
        bound *= 2
    left = bound // 2
    right = min(bound, len(arr)) - 1
    while left <= right:
        mid = left + (right - left) // 2
        if arr[mid] == target:
            return mid
        if arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1


SEARCH_ALGORITHMS = {
    'linear': ('Linear', linear_search),
    'binary': ('Binary', binary_search),
    'ternary': ('Ternary', ternary_search),
    'jump': ('Jump', jump_search),
    'interpolation': ('Interpolation', interpolation_search),
    'exponential': ('Exponential', exponential_search),
}


MAX_VISUAL_VALUES = 50
MAX_TRACE_STEPS = 120

SEARCH_DETAILS = {
    'linear': ('Checks every value in sequence.', 'O(n)', 'O(1)', 'Any array'),
    'binary': ('Repeatedly splits a sorted array in half.', 'O(log n)', 'O(1)', 'Sorted array'),
    'ternary': ('Repeatedly divides a sorted array into three parts.', 'O(log3 n)', 'O(1)', 'Sorted array'),
    'jump': ('Jumps by fixed blocks, then searches the final block.', 'O(sqrt(n))', 'O(1)', 'Sorted array'),
    'interpolation': ('Estimates the target position from value spacing.', 'O(log log n)', 'O(1)', 'Sorted, uniformly spaced'),
    'exponential': ('Finds a growing range, then uses binary search.', 'O(log n)', 'O(1)', 'Sorted array'),
}


def _sample_array(values, limit=MAX_VISUAL_VALUES):
    if len(values) <= limit:
        return values.copy()
    if limit == 1:
        return [values[0]]
    step = (len(values) - 1) / (limit - 1)
    return [values[round(index * step)] for index in range(limit)]


def _record_search_step(steps, active, message, found=None):
    if steps is not None and len(steps) < MAX_TRACE_STEPS:
        steps.append({
            'active': active,
            'message': message,
            'found': found,
        })


def traced_linear_search(arr, target, steps):
    for index, value in enumerate(arr):
        _record_search_step(steps, [index], f'Check index {index}: {value}.')
        if value == target:
            _record_search_step(steps, [index], f'Target {target} found at index {index}.', index)
            return index
    _record_search_step(steps, [], f'Target {target} was not found.')
    return -1


def traced_binary_search(arr, target, steps):
    low = 0
    high = len(arr) - 1
    while low <= high:
        mid = low + (high - low) // 2
        _record_search_step(steps, [low, mid, high], f'Search range {low}-{high}; check middle index {mid}: {arr[mid]}.')
        if arr[mid] == target:
            _record_search_step(steps, [mid], f'Target {target} found at index {mid}.', mid)
            return mid
        if arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    _record_search_step(steps, [], f'Target {target} was not found.')
    return -1


def traced_ternary_search(arr, target, steps):
    low = 0
    high = len(arr) - 1
    while low <= high:
        third = (high - low) // 3
        mid1 = low + third
        mid2 = high - third
        _record_search_step(steps, [low, mid1, mid2, high], f'Search range {low}-{high}; compare {arr[mid1]} and {arr[mid2]}.')
        if arr[mid1] == target:
            _record_search_step(steps, [mid1], f'Target {target} found at index {mid1}.', mid1)
            return mid1
        if arr[mid2] == target:
            _record_search_step(steps, [mid2], f'Target {target} found at index {mid2}.', mid2)
            return mid2
        if target < arr[mid1]:
            high = mid1 - 1
        elif target > arr[mid2]:
            low = mid2 + 1
        else:
            low = mid1 + 1
            high = mid2 - 1
    _record_search_step(steps, [], f'Target {target} was not found.')
    return -1


def traced_jump_search(arr, target, steps):
    length = len(arr)
    if length == 0:
        _record_search_step(steps, [], 'The array is empty.')
        return -1
    jump = max(1, int(math.sqrt(length)))
    previous = 0
    block = jump
    while previous < length and arr[min(block, length) - 1] < target:
        checked = min(block, length) - 1
        _record_search_step(steps, [checked], f'Jump to index {checked}: {arr[checked]} is below the target.')
        previous = block
        block += jump
    block_end = min(block, length)
    _record_search_step(steps, list(range(previous, block_end)), f'Search block from index {previous} to {block_end - 1}.')
    for index in range(previous, block_end):
        _record_search_step(steps, [index], f'Check index {index}: {arr[index]}.')
        if arr[index] == target:
            _record_search_step(steps, [index], f'Target {target} found at index {index}.', index)
            return index
    _record_search_step(steps, [], f'Target {target} was not found.')
    return -1


def traced_interpolation_search(arr, target, steps):
    low = 0
    high = len(arr) - 1
    while low <= high and arr[low] <= target <= arr[high]:
        if low == high:
            _record_search_step(steps, [low], f'Check the remaining index {low}: {arr[low]}.')
            if arr[low] == target:
                _record_search_step(steps, [low], f'Target {target} found at index {low}.', low)
                return low
            break
        value_range = arr[high] - arr[low]
        if value_range == 0:
            if arr[low] == target:
                _record_search_step(steps, [low], f'Target {target} found at index {low}.', low)
                return low
            break
        position = low + ((target - arr[low]) * (high - low)) // value_range
        position = max(low, min(position, high))
        _record_search_step(steps, [low, position, high], f'Estimate index {position} from the target value.')
        if arr[position] == target:
            _record_search_step(steps, [position], f'Target {target} found at index {position}.', position)
            return position
        if arr[position] < target:
            low = position + 1
        else:
            high = position - 1
    _record_search_step(steps, [], f'Target {target} was not found.')
    return -1


def traced_exponential_search(arr, target, steps):
    if not arr:
        _record_search_step(steps, [], 'The array is empty.')
        return -1
    _record_search_step(steps, [0], f'Check index 0: {arr[0]}.')
    if arr[0] == target:
        _record_search_step(steps, [0], f'Target {target} found at index 0.', 0)
        return 0
    bound = 1
    while bound < len(arr) and arr[bound] <= target:
        _record_search_step(steps, [bound], f'Expand range to index {bound}: {arr[bound]}.')
        bound *= 2
    left = bound // 2
    right = min(bound, len(arr)) - 1
    _record_search_step(steps, [left, right], f'Binary search the range {left}-{right}.')
    while left <= right:
        mid = left + (right - left) // 2
        _record_search_step(steps, [left, mid, right], f'Check middle index {mid}: {arr[mid]}.')
        if arr[mid] == target:
            _record_search_step(steps, [mid], f'Target {target} found at index {mid}.', mid)
            return mid
        if arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    _record_search_step(steps, [], f'Target {target} was not found.')
    return -1


@search_project.route('/works/search', methods=['GET', 'POST'])
def search_tool():
    array_text = ', '.join(str(value) for value in range(1, 1001))
    target_text = '1000'
    search_type = 'binary'
    result = None
    execution_time = None
    sorted_array = None
    error = None
    visualization_values = [value for value in range(1, 51)]
    visualization_source_length = 50
    steps = []
    comparison = SEARCH_DETAILS

    if request.method == 'POST':
        array_text = request.form.get('array', '').strip()
        target_text = request.form.get('target', '').strip()
        search_type = request.form.get('search_type', 'binary')
        try:
            if not array_text:
                raise ValueError('Enter at least one integer.')
            array = [int(value.strip()) for value in array_text.split(',') if value.strip()]
            if not array:
                raise ValueError('Enter at least one integer.')
            target = int(target_text)
            if search_type not in SEARCH_ALGORITHMS:
                raise ValueError('Choose a valid search algorithm.')
            sorted_array = array if search_type == 'linear' else sorted(array)
            trace = []
            traced_searches = {
                'linear': traced_linear_search,
                'binary': traced_binary_search,
                'ternary': traced_ternary_search,
                'jump': traced_jump_search,
                'interpolation': traced_interpolation_search,
                'exponential': traced_exponential_search,
            }
            started = time.perf_counter()
            result = SEARCH_ALGORITHMS[search_type][1](sorted_array, target)
            execution_time = (time.perf_counter() - started) * 1000
            traced_searches[search_type](sorted_array, target, trace)
            steps = trace
            visualization_values = _sample_array(sorted_array)
            visualization_source_length = len(sorted_array)
        except ValueError:
            error = 'Use comma-separated integers and an integer target.'

    if request.method == 'GET':
        visualization_values = _sample_array(list(range(1, 1001)))

    return render_template(
        'search.html',
        algorithms=SEARCH_ALGORITHMS,
        array_text=array_text,
        target_text=target_text,
        search_type=search_type,
        sorted_array=sorted_array,
        result=result,
        execution_time=execution_time,
        error=error,
        visualization_values=visualization_values,
        visualization_source_length=visualization_source_length,
        steps=steps,
        comparison=comparison,
    )
