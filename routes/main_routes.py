from flask import Blueprint, current_app, render_template, send_from_directory


main_routes = Blueprint('main_routes', __name__)


@main_routes.route('/')
def index():
    return render_template('index.html')


@main_routes.route('/download-cv')
def download_cv():
    return send_from_directory(
        current_app.static_folder,
        'images/my-cv.png',
        as_attachment=True,
        download_name='My CV.png',
    )


@main_routes.route('/profile')
def profile():
    return render_template('profile.html')


@main_routes.route('/works')
def works():
    return render_template('works.html')
