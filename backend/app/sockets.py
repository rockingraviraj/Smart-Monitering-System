from flask import session
from flask_socketio import disconnect, emit, join_room


def register_socket_handlers(socketio):
    @socketio.on("connect")
    def handle_connect():
        user_id = session.get("user_id")
        if not user_id:
            disconnect()
            return
        join_room(f"user:{user_id}")
        emit("notification", {"message": "Connected to live task updates."})
