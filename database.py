
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    usual_cycle_length = db.Column(db.Integer, default=28)
    usual_period_length = db.Column(db.Integer, default=5)

    periods = db.relationship(
        "Period", backref="user", cascade="all, delete-orphan"
    )
    logs = db.relationship(
        "DailyLog", backref="user", cascade="all, delete-orphan"
    )


class Period(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)


class DailyLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    log_date = db.Column(db.Date, nullable=False)
    flow = db.Column(db.String(20), default="Not recorded")
    symptoms = db.Column(db.String(500), default="")
    pain_level = db.Column(db.Integer, default=0)
    mood = db.Column(db.String(30), default="Not recorded")
    sleep_hours = db.Column(db.Float, nullable=True)
    water_glasses = db.Column(db.Integer, default=0)
    exercise_minutes = db.Column(db.Integer, default=0)
    stress_level = db.Column(db.Integer, default=0)
    notes = db.Column(db.String(1000), default="")
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    __table_args__ = (
        db.UniqueConstraint("user_id", "log_date", name="unique_user_log_date"),
    )
