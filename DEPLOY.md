# Deploy MindGrow on PythonAnywhere

After pushing your code to GitHub, follow these steps on [PythonAnywhere](https://www.pythonanywhere.com).

## 1. Clone the repo

In a **Bash** console on PythonAnywhere:

```bash
cd ~
git clone https://github.com/Drmartoh/mindgrow.git
cd mindgrow
```

## 2. Virtualenv and dependencies

```bash
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

(Use the Python version available on your account, e.g. `python3.10` or `python3.11`.)

## 3. Environment variables

Create a `.env` in the project root (or set variables in **Web** → **Environment**):

```bash
cp .env.example .env
# Edit .env with your values (see below)
```

Recommended for production:

- `DJANGO_ENV=production`
- `DJANGO_SECRET_KEY=<a-long-random-secret>`
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS=yourusername.pythonanywhere.com`
- Optionally `STATIC_ROOT=/home/yourusername/mindgrow/staticfiles`

For SQLite (default), you don’t need `DB_*`. For PostgreSQL, set `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.

## 4. Database and superuser

```bash
source venv/bin/activate
python manage.py migrate
python manage.py createsuperuser
```

## 5. Static files

```bash
python manage.py collectstatic --noinput
```

## 6. Web app configuration

In the **Web** tab:

1. **Source code**  
   - Set your project path, e.g. `/home/yourusername/mindgrow`.

2. **WSGI configuration file**  
   - Click the link to edit the WSGI file.  
   - Replace its contents (or the Django section) with something like:

```python
import os
import sys

path = '/home/yourusername/mindgrow'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

Replace `yourusername` with your PythonAnywhere username.

3. **Virtualenv**  
   - Set to: `/home/yourusername/mindgrow/venv`

4. **Static files** (optional; WhiteNoise can serve them too)  
   - URL: `/static/`  
   - Directory: `/home/yourusername/mindgrow/staticfiles`

5. **Environment variables** (if not using `.env`)  
   - Add e.g. `DJANGO_ENV=production`, `DJANGO_SECRET_KEY=...`, `DJANGO_ALLOWED_HOSTS=yourusername.pythonanywhere.com`.

## 7. Reload

Click **Reload** for your web app. Your site should be at:

**https://yourusername.pythonanywhere.com/**

Admin: **https://yourusername.pythonanywhere.com/admin/**

## Updating after Git push

```bash
cd ~/mindgrow
git pull
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

Then reload the web app in the **Web** tab.
