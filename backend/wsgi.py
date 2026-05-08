from app import create_app, socketio

app = create_app()

__all__ = ["app", "socketio"]
