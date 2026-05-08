from flask import Flask

from .config import Config
from .extensions import db, socketio


def create_app(config_class=Config):
    app = Flask(
        __name__,
        template_folder="../../frontend/templates",
        static_folder="../../frontend/static",
        static_url_path="/static",
    )
    app.config.from_object(config_class)

    db.init_app(app)
    socketio.init_app(app, cors_allowed_origins=app.config["SOCKETIO_CORS_ORIGINS"])

    from .api.analytics import analytics_bp
    from .api.auth import auth_bp
    from .api.tasks import tasks_bp
    from .routes.pages import pages_bp
    from .sockets import register_socket_handlers

    app.register_blueprint(pages_bp)
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(tasks_bp, url_prefix="/api/tasks")
    app.register_blueprint(analytics_bp, url_prefix="/api/analytics")
    register_socket_handlers(socketio)

    with app.app_context():
        db.create_all()

    return app
