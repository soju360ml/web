from flask import Flask
from .decorators.auth import inject_auth_status

def create_app():
    app = Flask(__name__)

    # 보안사항
    app.config[] =

    from .views import main_views
    from .views import auth_views
    app.register_blueprint(main_views.bp)
    app.register_blueprint(auth_views.bp)
    app.context_processor(inject_auth_status)

    return app