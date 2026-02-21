# MindGrow – Adaptive Learning Platform

Monolithic Django app: custom user roles, curriculum (CBC/Elementary), skills, questions, adaptive engine, HTMX question flow, Tailwind UI, PythonAnywhere-ready.

## Quick start

```bash
cd mindgrow
pip install -r requirements.txt
cp .env.example .env   # optional: set DJANGO_ENV, DB_*, etc.
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- **Login:** http://127.0.0.1:8000/
- **Admin:** http://127.0.0.1:8000/admin/

Create a **Curriculum** (CBC or Elementary), add **Skills**, then **Questions** (with options A/B and correct_answer). Sign up as a **Student** and use “Continue Learning” on the dashboard.

## Project structure

```
mindgrow/
├── config/                 # Project config
│   ├── settings/
│   │   ├── base.py         # Shared settings, DB, static, WhiteNoise
│   │   ├── development.py
│   │   └── production.py
│   └── urls.py
├── core/                   # Auth & dashboards
│   ├── models.py          # User (roles), StudentGuardian
│   ├── views.py           # Login, signup, dashboard redirect, role dashboards
│   └── urls.py
├── curriculum/
│   ├── models.py          # Curriculum, Skill, Question, StudentSkillProgress, QuestionAttempt
│   ├── views.py           # Continue learning (HTMX), submit answer, skill progress
│   ├── services/
│   │   └── adaptive_engine.py  # Next question selection by mastery/difficulty
│   └── urls.py
├── subscriptions/
│   └── models.py          # Plan, Subscription
├── templates/
│   ├── base.html          # Layout, sidebar, navbar, Tailwind + HTMX + Alpine
│   ├── components/       # Card, Button, Progress bar, Badge, Table
│   ├── core/              # login, signup
│   ├── dashboards/        # student, parent, teacher
│   └── curriculum/       # partials (question_card, answer_result, no_questions), skill_progress
├── static/
│   └── css/               # Tailwind input + optional dist
├── requirements.txt
├── .env.example
└── tailwind.config.js
```

## User roles

- **student** – Continue Learning, progress, adaptive questions
- **parent** – Dashboard with linked students (via StudentGuardian)
- **teacher** / **school_admin** – Teacher dashboard
- **platform_admin** – Same as teacher (or point to admin)

## Question flow (HTMX)

1. Student opens dashboard → “Continue Learning” area loads with `hx-get="{% url 'curriculum:continue_learning' %}"`.
2. Adaptive engine picks next question → partial `question_card.html` is rendered.
3. Student submits answer → `hx-post` to `submit_answer` → `answer_result.html` with correct/incorrect and next question loaded via `hx-get` again.

## Styling

- **Primary:** #2563EB  
- **Success:** #22C55E  
- **Warning:** #F59E0B  
- **Background:** #F8FAFC  
- **Dark text:** #0F172A  
- **Font:** Inter  

Tailwind: CDN in `base.html` for dev. For production CSS build:

```bash
npm install
npm run build:css
```

Then in `base.html` switch to `{% static 'css/dist/output.css' %}` and remove the Tailwind CDN script if you prefer.

## PythonAnywhere

1. Push code to a repo and clone on PythonAnywhere (or upload).
2. Create a virtualenv and install: `pip install -r requirements.txt`.
3. Set in **Web** → **Code**:
   - **WSGI:** point to `config.wsgi.application` (path to your project).
4. **Environment variables** (Web → Environment):
   - `DJANGO_ENV=production`
   - `DJANGO_SECRET_KEY=...`
   - `DJANGO_ALLOWED_HOSTS=yourusername.pythonanywhere.com`
   - `DB_*` if using PostgreSQL (or use SQLite and set path in `settings/production.py` if needed).
5. **Static files:**  
   - URL: `/static/`  
   - Directory: e.g. `.../mindgrow/staticfiles`  
   Run `python manage.py collectstatic` (with `DEBUG=False` and `STATIC_ROOT` set).
6. Reload the app.

WhiteNoise is already in middleware; if you serve static via PythonAnywhere’s static mapping, you can keep it for fallback or disable it and rely on the host.
