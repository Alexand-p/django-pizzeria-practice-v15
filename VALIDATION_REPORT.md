# Validation report — version 2.0.0

## Checks executed in the build workspace

| Check | Result | Evidence |
|---|---|---|
| Python source syntax | PASS | `python -m compileall -q manage.py pizza_project pizzeria` |
| JavaScript syntax | PASS | `node --check static/js/site.js` |
| CSS parser | PASS | `tinycss2`: 343 top-level rules, 0 parse errors |
| Static asset references in templates and CSS | PASS | No missing local references |
| Django URL names referenced by templates | PASS | No unknown URL names |
| Django template block pairs | PASS | No block/if/for pairing mismatches |
| Local video/audio containers | PASS | `ffprobe`: MP4 5.0 s, WAV 4.0 s |
| Bundled font and font licence | PASS | `static/fonts/DejaVuSans.ttf` and licence file are present |
| Image assets | PASS | SVG files parsed as XML; three generated employee portraits are included as JPEG |
| Template and Python source inventory | PASS | 30 HTML templates, 27 Python files parsed/compiled |
| Bootstrap references | PASS | No Bootstrap CDN or stylesheet references |

## Checks not executable in this workspace

The build workspace does not have Django installed and outbound package access is unavailable. Therefore these checks have **not** been represented as passed:

- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py migrate`
- `python manage.py test pizzeria`
- live browser workflow checks against PythonAnywhere
- W3C Nu HTML Checker validation of rendered pages

Run the Django checks in the project's Python 3.10 virtual environment after pulling version 2.0.0. The focused regression tests are included in `pizzeria/tests/test_site_completion.py`.

## Required deployment verification

After migration and static collection on PythonAnywhere, open `/`, `/news/`, `/faq/`, `/contacts/`, `/about/`, `/promos/`, `/cart/`, `/checkout/` and `/demo/`. Then validate the public URL with the W3C Nu HTML Checker and save its results for the defence. A source ZIP alone cannot prove that the live database migration or host configuration succeeded.
