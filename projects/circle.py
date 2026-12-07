from flask import Blueprint, render_template, request

circle_project = Blueprint('circle_project', __name__)


@circle_project.route('/works/area/circle', methods=['GET', 'POST'])
def acircle():
    result = None
    error = None
    radius = ''
    if request.method == 'POST':
        radius = request.form.get('radius', '').strip()
        try:
            radius_value = float(radius)
            if radius_value <= 0:
                raise ValueError
            result = 3.141592653589793 * radius_value ** 2
        except ValueError:
            error = 'Enter a number greater than zero for the radius.'
    return render_template('circle.html', result=result, error=error, radius=radius)
