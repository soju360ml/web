from flask import Blueprint, render_template

bp = Blueprint('main', __name__, url_prefix='/main')

from ..decorators import login_required

@bp.route('/')
@login_required
def index():
    return render_template('index.html', message="Hello")