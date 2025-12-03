# FastAPI Restaurant Backend

Small FastAPI backend for a restaurant / fast-food ordering system.

The idea of the project is simple:

- Users can **register and log in**
- Some users are **admins**
- Admins can create **dishes** and **addons** (extra cheese, bacon, sauces…)
- Logged-in users can **place orders** that contain dishes + selected addons
- Authentication is handled with **JWT** and all DB access goes through **SQLAlchemy**

> This repository contains **only the backend** – frontend can be done based on your preferences

---

## 1. Tech stack

- **Python 3.9+**
- **FastAPI** – web framework
- **Uvicorn** – ASGI server
- **SQLAlchemy 2.x** – ORM and DB layer
- **SQLite** – local database
- **Pydantic v2** – request/response validation
- **JWT** via `python-jose`
- **passlib[bcrypt]** – password hashing

---

## 2. Project structure


fastfood-api/
├─ main.py
├─ requirements.txt
├─ fastfood.db                 # created automatically after first run (SQLite)
└─ app/
   ├─ __init__.py
   ├─ config.py                # settings: SECRET_KEY, algorithm, token expiry...
   ├─ database.py              # SQLAlchemy engine, SessionLocal, Base
   ├─ models.py                # SQLAlchemy models
   ├─ schemas.py               # Pydantic schemas
   ├─ utils.py                 # helper functions (hashing, token creation, deps)
   └─ routers/
      ├─ __init__.py
      ├─ auth.py               # login, current user, JWT
      ├─ users.py              # (optionally) register/list users
      ├─ dishes.py             # CRUD for dishes
      ├─ addons.py             # CRUD for addons
      └─ orders.py             # create orders and list user orders
