from app import create_app
from app.extensions import db
from app.models import Task, User


def run():
    app = create_app()
    with app.app_context():
        user = User.query.filter_by(email="demo@example.com").first()
        if not user:
            user = User(name="Demo User", email="demo@example.com")
            user.set_password("password123")
            db.session.add(user)
            db.session.flush()

        if not Task.query.filter_by(user_id=user.id).first():
            db.session.add_all(
                [
                    Task(
                        user_id=user.id,
                        title="Finalize API documentation",
                        description="Review request and response examples for every REST endpoint.",
                        priority="high",
                        status="in_progress",
                    ),
                    Task(
                        user_id=user.id,
                        title="Record demo video",
                        description="Create a 2-3 minute walkthrough for the internship submission.",
                        priority="urgent",
                        status="pending",
                    ),
                    Task(
                        user_id=user.id,
                        title="Verify analytics module",
                        description="Confirm Pandas and NumPy totals match task data.",
                        priority="medium",
                        status="completed",
                    ),
                ]
            )
        db.session.commit()
        print("Seed data ready. Login with demo@example.com / password123")


if __name__ == "__main__":
    run()
