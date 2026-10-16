import os
import csv
import io
from sqlalchemy import or_
from datetime import date, datetime, timedelta
from flask import (
    Flask, render_template, redirect, url_for,
    request, flash, make_response
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash

from database import db, User, Period, DailyLog
from cycle_calculator import get_cycle_information


app = Flask(__name__)

# Set SECRET_KEY in your environment before public deployment.
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "local-development-key-change-before-deployment"
)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///health_tracker.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if len(username) < 3:
            flash("Username must contain at least 3 characters.")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.")
        elif User.query.filter_by(username=username).first():
            flash("That username is already registered.")
        else:
            user = User(
                username=username,
                password_hash=generate_password_hash(password)
            )
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("dashboard"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for("dashboard"))

        flash("Incorrect username or password.")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    periods = Period.query.filter_by(user_id=current_user.id).order_by(
        Period.start_date.asc()
    ).all()

    info = get_cycle_information(
        periods, current_user.usual_cycle_length
    )

    today_log = DailyLog.query.filter_by(
        user_id=current_user.id, log_date=date.today()
    ).first()

    recent_logs = DailyLog.query.filter_by(
        user_id=current_user.id
    ).order_by(DailyLog.log_date.desc()).limit(5).all()

    return render_template(
        "dashboard.html",
        info=info,
        today=today_log,
        recent_logs=recent_logs
    )


@app.route("/calendar", methods=["GET", "POST"])
@login_required
def calendar():
    if request.method == "POST":
        try:
            start = date.fromisoformat(request.form["start_date"])
            end_text = request.form.get("end_date", "")
            end = date.fromisoformat(end_text) if end_text else None

            if start > date.today():
                flash("A recorded period start cannot be in the future.")
            elif end and (end < start or end > date.today()):
                flash("Please check the period end date.")
            else:
                overlap = Period.query.filter(
                    Period.user_id == current_user.id,
                    Period.start_date <= (end or start),
                    db.or_(Period.end_date.is_(None),
                           Period.end_date >= start)
                ).first()

                if overlap:
                    flash("These dates overlap an existing period record.")
                else:
                    period = Period(
                        start_date=start,
                        end_date=end,
                        user_id=current_user.id
                    )
                    db.session.add(period)
                    db.session.commit()
                    flash("Period record saved.")

        except (ValueError, KeyError):
            flash("Please enter valid dates.")

        return redirect(url_for("calendar"))

    periods = Period.query.filter_by(
        user_id=current_user.id
    ).order_by(Period.start_date.desc()).all()

    return render_template(
    "calendar.html",
    periods=periods,
    today=date.today().isoformat()
)

@app.route("/period/delete/<int:period_id>", methods=["POST"])
@login_required
def delete_period(period_id):
    period = db.session.get(Period, period_id)

    if period and period.user_id == current_user.id:
        db.session.delete(period)
        db.session.commit()
        flash("Period record deleted.")

    return redirect(url_for("calendar"))


@app.route("/log", methods=["GET", "POST"])
@login_required
def daily_log():
    selected_date = date.today()

    if request.method == "POST":
        try:
            selected_date = date.fromisoformat(request.form["log_date"])

            if selected_date > date.today():
                flash("You cannot log wellness data for a future date.")
                return redirect(url_for("daily_log"))

            log = DailyLog.query.filter_by(
                user_id=current_user.id, log_date=selected_date
            ).first()

            if not log:
                log = DailyLog(
                    user_id=current_user.id, log_date=selected_date
                )
                db.session.add(log)

            log.flow = request.form.get("flow", "Not recorded")
            log.symptoms = request.form.get("symptoms", "").strip()[:500]
            log.mood = request.form.get("mood", "Not recorded")

            log.pain_level = int(request.form.get("pain_level", 0))
            log.water_glasses = int(request.form.get("water_glasses", 0))
            log.exercise_minutes = int(request.form.get("exercise_minutes", 0))
            log.stress_level = int(request.form.get("stress_level", 0))

            sleep_text = request.form.get("sleep_hours", "").strip()
            log.sleep_hours = float(sleep_text) if sleep_text else None
            log.notes = request.form.get("notes", "").strip()[:1000]

            if not 0 <= log.pain_level <= 5:
                raise ValueError("Pain level must be from 0 to 5.")
            if not 0 <= log.stress_level <= 5:
                raise ValueError("Stress level must be from 0 to 5.")
            if not 0 <= log.water_glasses <= 30:
                raise ValueError("Water intake must be from 0 to 30 glasses.")
            if not 0 <= log.exercise_minutes <= 1440:
                raise ValueError("Please enter valid exercise minutes.")
            if log.sleep_hours is not None and not 0 <= log.sleep_hours <= 24:
                raise ValueError("Sleep hours must be between 0 and 24.")

            db.session.commit()
            flash("Daily health log saved.")
            return redirect(url_for("daily_log", day=selected_date.isoformat()))

        except (ValueError, KeyError):
            db.session.rollback()
            flash("Please check the values you entered.")

    day_text = request.args.get("day")
    if day_text:
        try:
            selected_date = date.fromisoformat(day_text)
        except ValueError:
            selected_date = date.today()

    existing = DailyLog.query.filter_by(
        user_id=current_user.id, log_date=selected_date
    ).first()

    return render_template(
    "daily_log.html",
    selected_date=selected_date,
    log=existing,
    today=date.today().isoformat()
)


@app.route("/log/delete/<int:log_id>", methods=["POST"])
@login_required
def delete_log(log_id):
    log = db.session.get(DailyLog, log_id)

    if log and log.user_id == current_user.id:
        db.session.delete(log)
        db.session.commit()
        flash("Daily log deleted.")

    return redirect(url_for("insights"))


@app.route("/insights")
@login_required
def insights():
    periods = Period.query.filter_by(
        user_id=current_user.id
    ).order_by(Period.start_date.asc()).all()

    logs = DailyLog.query.filter_by(
        user_id=current_user.id
    ).order_by(DailyLog.log_date.asc()).all()

    cycle_lengths = []
    for i in range(1, len(periods)):
        length = (periods[i].start_date - periods[i - 1].start_date).days
        if 1 <= length <= 100:
            cycle_lengths.append(length)

    average_cycle = (
        round(sum(cycle_lengths) / len(cycle_lengths), 1)
        if cycle_lengths else None
    )

    labels = [log.log_date.strftime("%d %b") for log in logs]
    pain_values = [log.pain_level for log in logs]
    stress_values = [log.stress_level for log in logs]

    symptom_counts = {}
    for log in logs:
        for symptom in log.symptoms.split(","):
            symptom = symptom.strip()
            if symptom:
                symptom_counts[symptom] = symptom_counts.get(symptom, 0) + 1

    return render_template(
        "insights.html",
        periods=periods,
        logs=logs,
        average_cycle=average_cycle,
        labels=labels,
        pain_values=pain_values,
        stress_values=stress_values,
        symptom_counts=symptom_counts
    )


@app.route("/export")
@login_required
def export_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Date", "Flow", "Symptoms", "Pain level", "Mood",
        "Sleep hours", "Water glasses", "Exercise minutes",
        "Stress level", "Notes"
    ])

    logs = DailyLog.query.filter_by(
        user_id=current_user.id
    ).order_by(DailyLog.log_date.asc()).all()

    for log in logs:
        writer.writerow([
            log.log_date, log.flow, log.symptoms, log.pain_level,
            log.mood, log.sleep_hours, log.water_glasses,
            log.exercise_minutes, log.stress_level, log.notes
        ])

    response = make_response(output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = "attachment; filename=health_logs.csv"
    return response


@app.route("/learn")
@login_required
def learn():
    return render_template("learn.html")


@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        try:
            cycle_length = int(request.form["cycle_length"])
            period_length = int(request.form["period_length"])

            if not 15 <= cycle_length <= 60:
                raise ValueError
            if not 1 <= period_length <= 15:
                raise ValueError

            current_user.usual_cycle_length = cycle_length
            current_user.usual_period_length = period_length
            db.session.commit()
            flash("Settings updated.")

        except (ValueError, KeyError):
            flash("Enter a cycle length of 15–60 days and period duration of 1–15 days.")

        return redirect(url_for("settings"))

    return render_template("settings.html")


if __name__ == "__main__":
    app.run(debug=True)
