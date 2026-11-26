#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT="/home/savchenkoalexander99/django-pizzeria-practice-v15"
VENV="$PROJECT/venv"
WSGI="/var/www/savchenkoalexander99_pythonanywhere_com_wsgi.py"
BACKUP="$HOME/deploy-backups/pizzeria-v2.0.1-$(date +%Y%m%d_%H%M%S)"

cd "$PROJECT"
test -f manage.py || { echo "ERROR: manage.py not found"; exit 1; }
test -d .git || { echo "ERROR: Git repository not found"; exit 1; }
test -x "$VENV/bin/python" || { echo "ERROR: virtualenv not found"; exit 1; }
test -f "$WSGI" || { echo "ERROR: WSGI file not found"; exit 1; }

mkdir -p "$BACKUP"
[ ! -f db.sqlite3 ] || cp -a db.sqlite3 "$BACKUP/"
[ ! -f pizza_project/settings.py ] || cp -a pizza_project/settings.py "$BACKUP/"
[ ! -f requirements.txt ] || cp -a requirements.txt "$BACKUP/"
[ ! -f .env ] || cp -a .env "$BACKUP/"
echo "Backup: $BACKUP"

# Keep the PythonAnywhere-specific settings.py. This release does not edit it.
# Reset only a locally modified requirements file after backing it up.
if ! git diff --quiet HEAD -- requirements.txt; then
    git restore --source=HEAD --staged --worktree -- requirements.txt
fi

git fetch origin
git merge-base --is-ancestor HEAD origin/main || {
    echo "ERROR: local history is not a fast-forward ancestor of origin/main"
    echo "No pull or deployment was performed."
    exit 1
}
git pull --ff-only origin main

source "$VENV/bin/activate"
python -m pip install -r requirements.txt
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --noinput
python manage.py test pizzeria
python manage.py collectstatic --noinput

touch "$WSGI"
echo "Deployment steps completed. Verify the website in a browser."
echo "Commit: $(git log -1 --oneline)"
echo "Backup: $BACKUP"
