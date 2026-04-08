Project Approval System

Team Members:

- Brandon Anderson
- Wyatt Humphrey
- Nelson Chicas-Rivas
- Kyle Estes
- Camille Hubley

Description:
A system for submitting, tracking, and managing project approvals.

Tech Stack:

How to Set Up

## Prerequisites

Make sure you have the following installed before starting:

- Python 3 — check with `python3 --version`
- Git — check with `git --version`

---

## Step 1 — Clone the Repo

```
git clone <https://github.com/kyleestes00/project-approval-system/>
cd project-approval-system
```

## Step 2 — Create Virtual Environment

```
python3 -m venv venv
```

## Step 3 — Activate Virtual Environment

```
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal line.

## Step 4 — Install Dependencies

```
pip install -r requirements.txt
```

## Step 5 — Run Migrations

```
python manage.py migrate
```

## Step 6 — Start the Server

```
python manage.py runserver
```

Visit **<http://127.0.0.1:8000>** in your browser to test

---

## Daily Workflow

Before starting work — always pull first:

```
git pull origin main
```

After making changes:

```
git add .
git commit -m "describe what you changed"
git push origin main
```

---

## Running Tests

To run tests type ```pytest``` into the command line from the global directory.

```
cd project-approval-system
```
```
pytest
```
