from flask import Blueprint, render_template, request

triangle_project = Blueprint('triangle_project', __name__)


@triangle_project.route('/works/area/triangle', methods=['GET', 'POST'])
def atriangle():
    result = None
    error = None
    base = ''
    height = ''
    if request.method == 'POST':
        base = request.form.get('base', '').strip()
        height = request.form.get('height', '').strip()
        try:
            base_value = float(base)
            height_value = float(height)
            if base_value <= 0 or height_value <= 0:
                raise ValueError
            result = base_value * height_value / 2
        except ValueError:
            error = 'Enter numbers greater than zero for both base and height.'
    return render_template(
        'triangle.html',
        result=result,
        error=error,
        base=base,
        height=height,
    )
