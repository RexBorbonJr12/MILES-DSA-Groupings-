from flask import Blueprint, render_template, request

uppercase_project = Blueprint('uppercase_project', __name__)


@uppercase_project.route('/works/uppercase', methods=['GET', 'POST'])
def uppercase():
    result = None
    if request.method == 'POST':
        result = request.form.get('inputString', '').upper()
    return render_template('touppercase.html', result=result)
