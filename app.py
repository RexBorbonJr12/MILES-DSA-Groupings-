from flask import Flask

from routes.main_routes import main_routes
from routes.contact_routes import contact_routes

from projects.binary_tree import binary_tree_project
from projects.circle import circle_project
from projects.infix_to_postfix import infix_to_postfix_project
from projects.linked_list import linked_list_project
from projects.queue import queue_project
from projects.search import search_project
from projects.sorting import sorting_project
from projects.stack import stack_project
from projects.triangle import triangle_project
from projects.uppercase import uppercase_project

app = Flask(__name__)

for blueprint in (
    main_routes,
    contact_routes,
    uppercase_project,
    circle_project,
    binary_tree_project,
    infix_to_postfix_project,
    triangle_project,
    linked_list_project,
    queue_project,
    stack_project,
    search_project,
    sorting_project,
):
    app.register_blueprint(blueprint)

if __name__ == "__main__":
    app.run(debug=True)
