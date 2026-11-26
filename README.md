
# 🌸 FlowWell — Menstrual Cycle & Wellness Tracker

**Understand your cycle. Care for yourself.**

FlowWell is a personal menstrual cycle and wellness web application built with Python and Flask. Users can create an account, track period dates, log symptoms and daily wellness habits, estimate cycle patterns, view trends, and learn about menstrual health.

> **Disclaimer:** Cycle estimates and phase labels are approximate and are not medical advice or fertility guidance.

**Repository:** [github.com/ishikagangwal06-tech/FlowWell](https://github.com/ishikagangwal06-tech/FlowWell)

## ✨ Features

- Account registration, login, logout, and protected routes
- Period start/end date tracking with overlap and future-date validation
- Estimated cycle day, average cycle length, next period, and phase label
- Daily logs for flow, symptoms, pain, mood, sleep, water, exercise, stress, and notes
- Personalized cycle-length and period-duration settings
- Dashboard with current estimates and recent logs
- Insights with pain/stress charts and frequently recorded symptoms
- Editable daily and period history
- CSV export of personal wellness logs
- General menstrual health education
- Responsive interface for desktop and mobile

## 🛠️ Tech Stack

| Category | Technologies |
| --- | --- |
| Backend | Python, Flask |
| Database | SQLite, Flask-SQLAlchemy, SQLAlchemy |
| Authentication | Flask-Login, Werkzeug password hashing |
| Templates | Jinja2 |
| Frontend | HTML, CSS, JavaScript |
| Visualization | Chart.js |
| Styling assets | Google Fonts |

## 📁 Project Structure

```text
FlowWell/
├── app.py                  # Flask routes, validation, authentication, CSV export
├── cycle_calculator.py     # Cycle estimates and phase calculations
├── database.py             # SQLAlchemy models and relationships
├── requirements.txt        # Python dependencies
├── instance/
│   └── health_tracker.db   # Local SQLite database
├── static/
│   ├── style.css           # Responsive application styling
│   └── script.js           # Chart.js configuration
└── templates/
    ├── base.html           # Shared layout and navigation
    ├── login.html          # Sign-in page
    ├── signup.html         # Registration page
    ├── dashboard.html      # Cycle summary and recent logs
    ├── calendar.html       # Period history and date entry
    ├── daily_log.html      # Daily wellness form
    ├── insights.html       # Charts, summaries, and log history
    ├── learn.html          # Menstrual health education
    └── settings.html       # Personal cycle preferences
```

The `.venv/` directory and local SQLite database are excluded by Git through `.gitignore`.

## ⚙️ How It Works

- Flask-Login manages user sessions, and each period or daily log is associated with the logged-in user's ID.
- Passwords are hashed with Werkzeug before being stored in SQLite.
- Period intervals are validated, sorted, and used to calculate an average cycle length. The latest period start determines the current cycle day and estimated next period.
- A unique database constraint prevents multiple daily logs for the same user and date.
- The Insights page sends chronological pain, stress, and symptom data to Chart.js or summarizes it in Jinja templates.
- CSV export generates a downloadable file using Python's `csv` and `io` modules.

## 🚀 Getting Started

### Prerequisites

- Python 3
- `pip`
- Python `venv`

### Installation

```bash
git clone https://github.com/ishikagangwal06-tech/FlowWell.git
cd FlowWell

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
export SECRET_KEY="replace-with-a-long-random-value"

python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser.

The application creates the SQLite database and required tables when it starts. `SECRET_KEY` defaults to a development-only value when unset and should be replaced before deployment. No `.env.example` or deployment configuration is currently included.

## 🔮 Future Enhancements

- CSRF protection and additional account-security controls
- Account deletion and privacy-policy support
- Automated tests for authentication, calculations, and validation
- Production deployment with a WSGI server
- More configurable reminders and date-range charts

## 🎯 Key Learnings

This project provided experience building a complete Flask application with relational database models, server-side authentication, Jinja templates, form validation, date calculations, responsive CSS, data visualization, and CSV generation.

## 👩‍💻 Author

**Ishika Gangwal**

- GitHub: [ishikagangwal06-tech](https://github.com/ishikagangwal06-tech)
- Repository: [FlowWell](https://github.com/ishikagangwal06-tech/FlowWell)

---

Built to make everyday cycle and wellness tracking simple, understandable, and personal.
