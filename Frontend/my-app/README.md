# Smart Quiz

A quiz platform where teachers create timed quizzes and students attempt them. Answers are graded automatically on the server, and results are stored for both students and teachers.

The backend is a REST API built with Django and Django REST Framework. The frontend is a React app (Vite) styled with Tailwind CSS.

---

## Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [Project Structure](#project-structure)
4. [Getting Started](#getting-started)
5. [Frontend](#frontend)
6. [Data Model](#data-model)
7. [How a Quiz Attempt Works](#how-a-quiz-attempt-works)
8. [API Reference](#api-reference)
9. [Authentication](#authentication)
10. [Permissions and Security](#permissions-and-security)
11. [Running Tests](#running-tests)
12. [Git Workflow](#git-workflow)
13. [Roadmap](#roadmap)
14. [Troubleshooting](#troubleshooting)

---

## Features

**Accounts**
- Registration and login for teachers and students (JWT authentication)
- Separate `Teacherprofile` and `Studentprofile` linked one-to-one to the user

**Teachers**
- Create, list, view, update and delete their own quizzes
- Add questions with multiple choices in a single request
- Validation: at least 2 choices and exactly 1 correct choice per question
- Publish or unpublish a quiz
- Set a time limit (`duration_minutes`) per quiz
- View every student's result for each quiz

**Students**
- Start a published quiz (the timer starts at that moment)
- Receive questions without the correct answers
- Submit answers and get an instant graded result
- View their own result history
- One attempt per quiz
- Dashboard with summary numbers, available quizzes and a results table

**Server-side timing**
- The server stores the start time and calculates the deadline
- Refreshing the page does not reset the clock
- Late answers are rejected; a short grace period covers network delay

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Django, Django REST Framework |
| Auth | JWT (SimpleJWT) |
| Database | SQLite (development) |
| Frontend | React + Vite (JavaScript, ESLint) |
| Styling | Tailwind CSS (via the `@tailwindcss/vite` plugin) |
| API testing | Postman, Django `APITestCase` |

---

## Project Structure

```
smart-quiz/
├── Backend/
│   ├── config/          # settings, root urls, wsgi/asgi
│   ├── users/           # user model, login/registration, permissions (isTeacher, isStudent)
│   ├── teachers/        # Teacherprofile
│   ├── students/        # Studentprofile
│   ├── quiz/            # quizzes, questions, choices, attempts, answers, views, tests
│   ├── manage.py
│   └── venv/            # virtual environment (not committed)
└── Frontend/
    └── my-app/
        ├── public/
        ├── src/
        │   ├── auth/
        │   │   ├── Login.jsx
        │   │   ├── Signup.jsx
        │   │   ├── Forgotpassword.jsx
        │   │   └── Resetpassword.jsx
        │   ├── pages/
        │   │   ├── Home.jsx
        │   │   └── StudentDashboard.jsx
        │   ├── App.jsx
        │   ├── main.jsx
        │   └── index.css      # contains only: @import "tailwindcss";
        ├── index.html
        ├── package.json
        └── vite.config.js
```

Backend code is split by what the data is about, not by who uses it. All views that touch `Quiz`, `attempt` or `Answer` live in the `quiz` app.

---

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- Git

### Backend

```bash
cd Backend

# create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# install dependencies
pip install django djangorestframework djangorestframework-simplejwt django-cors-headers

# configure environment variables (see below), then:
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000/`. The admin panel is at `/admin/`.

**Environment variables:** keep secrets (such as `SECRET_KEY`) in a `.env` file. This file must never be committed.

### Frontend

```bash
cd Frontend/my-app
npm install
npm run dev
```

The app runs at `http://localhost:5173/`. Start the backend first, since the login and dashboard pages call it.

### Creating test users
1. Open `/admin/` and create two users.
2. Create a `Teacherprofile` for one and a `Studentprofile` (name, email, roll number, semester) for the other.
3. Log in through the login page, or `POST /api/auth/login/`, to get tokens.

---

## Frontend

### Tailwind setup

Tailwind is added through its Vite plugin. These two pieces must be in place or pages will look unstyled.

```bash
npm install tailwindcss @tailwindcss/vite
```

`vite.config.js`:
```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
})
```

`src/index.css` (replace the Vite default styles with this one line):
```css
@import "tailwindcss";
```

Remove the default Vite styles in `App.css` as well. They set body flex centering and a width on `#root`, which break full-page layouts.

### Connecting to the backend (CORS)

The frontend runs on port 5173 and the API on port 8000, so the browser blocks requests unless Django allows them. Install `django-cors-headers` and add to `settings.py`:

```python
INSTALLED_APPS = [
    # ...
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",   # must be near the top, before CommonMiddleware
    # ...
]

CORS_ALLOWED_ORIGINS = ["http://localhost:5173"]
```

### Pages

| Route | File | Status |
|---|---|---|
| `/` | `pages/Home.jsx` | Landing page with features and how it works |
| `/login` | `auth/Login.jsx` | Calls `POST /api/auth/login/` and saves the tokens |
| `/signup` | `auth/Signup.jsx` | Form, validation and role choice done; **API call not connected yet** (uses a 1.5 second placeholder) |
| `/forgot-password` | `auth/Forgotpassword.jsx` | Exists |
| `/reset-password` | `auth/Resetpassword.jsx` | Exists |
| `/student/dashboard` | `pages/StudentDashboard.jsx` | Summary cards, available quizzes, results table |

Routes must be registered in your router (for example React Router). The paths above are the ones the pages link to. If you use different paths, update the links in the files.

### Student dashboard

`StudentDashboard.jsx` loads two things on mount:

- `GET /api/student/results/` for the summary cards and results table (exists)
- `GET /api/student/quizes/` for the available quizzes (**needs to be added to the backend**, see below)

Summary numbers are calculated in the browser from the results list: quizzes taken, average percentage, best percentage and how many were passed. If the quiz list request fails, the page shows a message in that section and everything else still works.

The Start quiz button links to `/student/quiz/<id>`, which is the quiz-taking screen. That page is not built yet.

### How the frontend handles login

- After a successful login, the `access` and `refresh` tokens are saved under the keys `access` and `refresh`.
- With "Keep me logged in" checked they go in `localStorage` (they survive closing the browser). Otherwise they go in `sessionStorage` (cleared when the tab closes).
- Protected requests send `Authorization: Bearer <access>`.
- If the token is missing or the API answers `401`, the app clears the tokens and redirects to `/login`.
- Refreshing an expired access token with the refresh token is **not implemented yet**.

### Configuration to check

At the top of `Login.jsx`:
```js
const LOGIN_URL = 'http://127.0.0.1:8000/api/auth/login/';
const IDENTIFIER_FIELD = 'username';   // change to 'email' if your login API expects email
```

`StudentDashboard.jsx` has `const API = 'http://127.0.0.1:8000/api'`. Before deploying, move the base URL into an environment variable (`VITE_API_URL` in a `.env` file, read with `import.meta.env.VITE_API_URL`) so it isn't hard coded in several files.

### Design

- Colours: black (`zinc-950`) and lime (`lime-400`, with `lime-50` as the page background and `lime-700` for small text on light backgrounds).
- Headings use the built-in serif font, body text the default sans font.
- Style is flat: thin borders, small corner radius, no shadows or glow effects.
- Forms: labels linked to inputs, Show/Hide on password fields, errors under each field, focus rings on all inputs and buttons.

---

## Data Model

```
Teacherprofile ──< Quiz ──< questions ──< Choice
                     │          │
                     │          └──< Answer >── Choice (selected)
                     │                  │
Studentprofile ──< attempt ──────────────┘
                     └── belongs to a Quiz
```

| Model | Purpose | Key fields |
|---|---|---|
| `Quiz` | A quiz created by a teacher | `teacher`, `title`, `description`, `quiz_subject`, `quiz_marks`, `duration_minutes`, `pass_percentage`, `is_published` |
| `questions` | A question in a quiz | `quiz`, `text`, `marks`, `question_type`, `explanation` |
| `Choice` | An option for a question | `questions`, `text`, `is_correct` |
| `attempt` | One student's try at a quiz, which is also the stored result | `quiz`, `student`, `status`, `started_at`, `submitted_at`, `score`, `total_marks` |
| `Answer` | The choice a student picked for one question | `attempt`, `questions`, `selected_choice`, `is_correct`, `marks_awarded` |

**Relationships (`related_name`)**
- `teacher.quizes.all()` returns a teacher's quizzes
- `quiz.questions.all()` returns a quiz's questions
- `question.choices.all()` returns a question's choices
- `quiz.attempts.all()` returns all attempts on a quiz
- `student.quiz_attempts.all()` returns a student's attempts
- `user.teacher_profile` and `user.student_profile` reach the profiles

**Computed values on `attempt`**
- `deadline` = `started_at` + the quiz's `duration_minutes`
- `percentage` = `score / total_marks * 100`
- `passed` = `percentage >= quiz.pass_percentage`

---

## How a Quiz Attempt Works

```
Student                              Server
-------                              ------
POST /start/        ───────────►     creates attempt, stores started_at (timer starts)
                    ◄───────────     deadline, remaining_time, questions (no is_correct)

(optional) POST /answer/ ──────►     saves one answer as it is picked

POST /submit/       ───────────►     checks the deadline, saves final answers, grades
                    ◄───────────     score, percentage, passed
```

**Grading** happens in `attempt.submit()`: it loops over the saved answers, awards each question's marks for a correct choice, sums the score, sets `total_marks` from the sum of the quiz's question marks, and marks the attempt `submitted`.

**Timing rules**
- The clock starts when the attempt row is created at `/start/`.
- Calling `/start/` again resumes the same attempt with the remaining time.
- A grace period (`GRACE = 15 seconds`) tolerates network delay on auto-submit.
- A late `/submit/` ignores the new payload and grades only answers that were already saved.
- A frontend countdown is for display only; the server is the authority. The quiz page should count down from `remaining_time`, not from the browser clock.

---

## API Reference

Base URL: `http://127.0.0.1:8000/api/`. All URLs end with a trailing slash. Send JSON with `Content-Type: application/json` and, where required, the header `Authorization: Bearer <access_token>`.

### Auth

| Method | Endpoint | Description |
|---|---|---|
| POST | `auth/login/` | Log in and receive access and refresh tokens |

(Registration endpoints live in the `users` app.)

### Teacher

| Method | Endpoint | Description |
|---|---|---|
| GET | `teacher/quizes/` | List my quizzes |
| POST | `teacher/quizes/` | Create a quiz |
| GET | `teacher/quizes/<quiz_id>/` | View a quiz |
| PATCH | `teacher/quizes/<quiz_id>/` | Update part of a quiz (e.g. publish) |
| DELETE | `teacher/quizes/<quiz_id>/` | Delete a quiz (blocked if students attempted it) |
| GET | `teacher/<quiz_id>/questions/` | List a quiz's questions with choices |
| POST | `teacher/<quiz_id>/questions/` | Add a question with choices |
| GET | `teacher/quizes/<quiz_id>/results/` | All students' results for a quiz |

**Create a quiz**
```json
{
  "title": "Geography Basics",
  "description": "Capitals quiz",
  "quiz_subject": "Geography",
  "quiz_marks": 10,
  "duration_minutes": 20,
  "pass_percentage": 50
}
```

**Add a question**
```json
{
  "text": "What is the capital of France?",
  "marks": 5,
  "choices": [
    {"text": "London", "is_correct": false},
    {"text": "Paris", "is_correct": true},
    {"text": "Berlin", "is_correct": false}
  ]
}
```

**Publish a quiz** (`PATCH teacher/quizes/<id>/`)
```json
{"is_published": true}
```

### Student

| Method | Endpoint | Description |
|---|---|---|
| GET | `student/quizes/` | List published quizzes with the student's status for each (**used by the dashboard; add this view if it is not in the backend yet**) |
| POST | `student/quizes/<quiz_id>/start/` | Start (or resume) the quiz and get the questions |
| POST | `student/quizes/<quiz_id>/answer/` | Save one answer (optional autosave) |
| POST | `student/quizes/<quiz_id>/submit/` | Submit and get the graded result |
| GET | `student/results/` | My submitted attempts |

**Quiz list response** (`GET student/quizes/`)
```json
[
  {
    "id": 3,
    "title": "Geography Basics",
    "description": "Capitals quiz",
    "quiz_subject": "Geography",
    "quiz_marks": 15,
    "duration_minutes": 20,
    "status": "not_started"
  }
]
```
`status` is `not_started`, `in_progress` or `submitted`.

**Start response**
```json
{
  "attempt_id": 6,
  "started_at": "2026-10-25T10:00:00Z",
  "deadline": "2026-10-25T10:10:00Z",
  "server_time": "2026-10-25T10:05:00Z",
  "remaining_time": 300,
  "questions": [
    {"id": 6, "text": "What is the capital of France?", "marks": 5,
     "choices": [{"id": 20, "text": "London"}, {"id": 21, "text": "Paris"}]}
  ]
}
```

**Submit and answer use ids, not text**
```json
{
  "answers": [
    {"question": 6, "selected_choice": 21},
    {"question": 7, "selected_choice": 23}
  ]
}
```
For `/answer/`, send a single object: `{"question": 6, "selected_choice": 21}`.

**Submit response**
```json
{
  "id": 4,
  "quiz_title": "Geography Basics",
  "student_name": "Ali",
  "attempt_number": 1,
  "score": 10,
  "total_marks": 15,
  "percentage": 67,
  "passed": true,
  "submitted_at": "2026-10-25T10:09:41Z"
}
```

### Common status codes

| Code | Meaning |
|---|---|
| 200 / 201 | Success / created |
| 204 | Deleted (no body) |
| 400 | Validation failed (the body names the field) |
| 401 | Missing or expired token |
| 403 | Logged in, but the wrong role |
| 404 | Not found, or not yours, or the quiz is unpublished |
| 405 | Wrong HTTP method for that URL |

---

## Authentication

JWT via SimpleJWT.

1. `POST /api/auth/login/` with credentials returns `access` and `refresh` tokens.
2. Send `Authorization: Bearer <access>` on every protected request. In Postman use the Authorization tab, type Bearer Token, and paste only the token.
3. Access tokens expire quickly (5 minutes by default). When you see `Token is expired`, log in again.

During development you can lengthen the lifetime in `settings.py`:

```python
from datetime import timedelta
SIMPLE_JWT = {"ACCESS_TOKEN_LIFETIME": timedelta(hours=1)}
```

See [How the frontend handles login](#how-the-frontend-handles-login) for where the tokens are stored in the browser.

---

## Permissions and Security

| Rule | Where it is enforced |
|---|---|
| Only teachers reach `teacher/...` endpoints | `isTeacher` permission |
| Only students reach `student/...` endpoints | `isStudent` permission |
| A teacher only sees and edits their own quizzes | Querysets filter by `teacher=request.user.teacher_profile` |
| Students only see published quizzes | `is_published=True` in the lookup |
| Students never see correct answers | Separate serializers without `is_correct` |
| Choices must belong to their question, and questions to their quiz | `get_object_or_404` with the relation in the lookup |
| One attempt per quiz | `/start/` blocks a submitted attempt; submit requires an in-progress one |
| Time limits are enforced on the server | `deadline` checks in the views |
| Submit is all-or-nothing | `transaction.atomic()` |

The frontend hides pages by role only for convenience. The backend permissions above are what actually protect the data.

---

## Running Tests

```bash
cd Backend
python manage.py test            # all tests
python manage.py test quiz       # only the quiz app
python manage.py test quiz.tests -v 2   # verbose, lists each test
```

Tests use `APITestCase` and `force_authenticate`, so no tokens are needed. Django builds a separate temporary database for each run, so real data is never touched.

Methods must be named `test_...` and sit inside a class that inherits from `APITestCase`, or Django reports "Found 0 test(s)".

Suggested coverage:
- Role permissions (403 for the wrong role, 401 without a token)
- Quiz and question creation and validation
- Students never receive `is_correct`
- Correct, wrong and late submissions
- No second attempt
- A teacher cannot access another teacher's quiz
- Deleting a quiz with and without attempts

There are no frontend tests yet.

---

## Git Workflow

The repository holds both parts, with the backend in `Backend/` and the frontend in `Frontend/`. `main` should always contain both.

- `main`: stable code, backend and frontend together
- Feature branches off `main` for each piece of work, for example `backend/question-edit` or `frontend/student-dashboard`

```bash
git checkout main
git pull origin main
git checkout -b frontend/student-dashboard
# work, then:
git status                 # check that only the files you meant to change are listed
git add Frontend/
git commit -m "Add student dashboard"
git push -u origin frontend/student-dashboard
```

Open a pull request into `main` on GitHub, merge it, then delete the branch.

Never commit `node_modules/`, `venv/`, `.env` files or database files. Check `git status` before each commit.

---

## Roadmap

**Backend**
- [ ] `GET student/quizes/` list endpoint for the dashboard
- [ ] Edit and delete a single question (with nested choice updates)
- [ ] `/answer/` autosave wired into the frontend quiz page
- [ ] Close expired `in_progress` attempts automatically (scheduled job)
- [ ] Result detail: which answers were right or wrong
- [ ] `/student/me/` endpoint so the dashboard can show the student's name
- [ ] Block edits to questions once a quiz has attempts
- [ ] Pagination and filtering
- [ ] More tests

**Frontend**
- [x] Home (landing) page
- [x] Login page connected to the API
- [x] Signup page UI with validation and password Show/Hide
- [ ] Connect the signup form to the registration endpoint, including the role
- [x] Student dashboard
- [ ] Router setup, route protection by role, and a shared API helper
- [ ] Refresh expired access tokens using the refresh token
- [ ] Student quiz page with countdown timer and auto-submit
- [ ] Student result detail page
- [ ] Teacher dashboard: create quizzes, add questions, view results
- [ ] Use an environment variable for the API base URL

**Deployment**
- [ ] `DEBUG=False`, `ALLOWED_HOSTS`, secrets in environment variables
- [ ] PostgreSQL instead of SQLite
- [ ] Production WSGI/ASGI server and static files
- [ ] Production CORS origins instead of `localhost:5173`

---

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `404` with an HTML page | Wrong or misspelled URL, or a route missing its trailing slash |
| `404` with `{"detail": "No Quiz matches the given query."}` | The quiz id is wrong, the quiz belongs to another teacher, or it is not published |
| `405 Method Not Allowed` | Wrong method, e.g. POST to a detail URL (use PATCH) |
| `500` on POST/PUT without a trailing slash | `APPEND_SLASH` cannot redirect a request with a body; add the `/` |
| `401` "Token is expired" | Log in again for a fresh access token |
| `403` | Using a teacher token on a student endpoint, or the reverse |
| `400` on submit | `selected_choice` must be a numeric choice id, and the choice must belong to that question |
| `500` | Open Postman's **Preview** tab, or read the traceback in the `runserver` terminal; the last lines name the problem |
| `Found 0 test(s)` | Test methods are not named `test_...`, are outside the class, or the file is not saved |
| Browser console shows a **CORS** error | `django-cors-headers` is not installed or `localhost:5173` is not in `CORS_ALLOWED_ORIGINS`; restart the Django server after changing settings |
| Frontend page looks unstyled | The Tailwind plugin is missing in `vite.config.js`, `index.css` does not contain `@import "tailwindcss";`, or the dev server was not restarted |
| Layout is squeezed or centered oddly | Default Vite styles are still in `index.css` or `App.css`; remove them |
| Login works but you are sent back to `/login` | The token is expired, or it was saved under a different storage (local vs session) than the one the page reads |
| "Could not reach the server" on login | The Django server is not running, or the URL at the top of `Login.jsx` is wrong |
| Dashboard shows "available quizzes could not be loaded" | The `student/quizes/` endpoint has not been added to the backend yet |
| Login always says incorrect password | `IDENTIFIER_FIELD` in `Login.jsx` does not match the field your API expects (`username` or `email`) |
| `npm run dev` fails after cloning | Run `npm install` inside `Frontend/my-app` first; `node_modules` is not committed |

---

## Notes for Contributors

- Use `raise ValidationError(...)`, never `return ValidationError(...)`.
- Use `defaults=` (with an s) in `update_or_create`.
- Keep the choices class `Status` and the field `status` separate on `attempt`.
- After changing a model, run `python manage.py makemigrations` and `python manage.py migrate`.
- Keep colours in Tailwind classes consistent with the lime and black theme; do not add new colour families without agreeing on them first.