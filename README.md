# Ecommerce Backend

This is the **backend** for the Ecommerce project, built with **Django** and **Django REST Framework (DRF)**.

## 🚀 Features
- User authentication & JWT support
- Product management (CRUD)
- Cart & checkout APIs
- Order management
- API ready to be consumed by the React frontend

## 🛠 Tech Stack
- Django 4.2
- Django REST Framework
- PostgreSQL (development)
- djangorestframework-simplejwt (JWT auth)

## 📦 Installation

```bash
# Clone repo
git clone https://github.com/kevinkevo/ecommerce-backend-1.git

# Create & activate virtual environment
python -m venv venv
source venv/bin/activate  # On Linux/macOS
venv\Scripts\activate     # On Windows

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run dev server
python manage.py runserver
