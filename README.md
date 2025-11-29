
# Recipe API (Django REST Framework)

This is a minimal implementation of a Recipe Management API with two roles: creator and viewer.

Quickstart:
1. Create virtualenv and install requirements: `pip install -r requirements.txt`
2. Run migrations: `python manage.py migrate`
3. Create a superuser: `python manage.py createsuperuser`
4. Run server: `python manage.py runserver`

Endpoints (examples):
- `POST /api/token-auth/` - get token (username, password)
- `GET /api/recipes/` - list recipes (any)
- `POST /api/recipes/` - create recipe (creator only)
- `PUT /api/recipes/{id}/` - modify recipe (creator only)
- `DELETE /api/recipes/{id}/` - delete recipe (creator only)
- `POST /api/recipes/bulk-upload/` - bulk upload xlsx (creator only) form field name `file`
- `GET /api/recipes/{id}/download/` - download recipe as PDF (authenticated)
- `POST /api/recipes/{id}/favourite/` - mark favourite (viewer or creator)
