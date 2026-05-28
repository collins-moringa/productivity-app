# Productivity App — Notes API

A RESTful Flask API for managing personal notes. Users register and log in with session-based authentication; each user can only view and modify their own notes.

## Features

- Session-based authentication with secure password hashing (bcrypt)
- Full CRUD for notes
- Paginated note listing
- Route protection — users cannot access other users' data

---

## Installation

```bash
# 1. Install dependencies
pipenv install

# 2. Activate the virtual environment
pipenv shell

# 3. Set environment variables (optional — defaults work for local dev)
export SECRET_KEY="your-secret-key"

# 4. Initialize and apply database migrations
flask db init
flask db migrate -m "initial migration"
flask db upgrade

# 5. Seed the database with sample data
python seed.py
```

---

## Running the App

```bash
python app.py
# Server starts on http://localhost:5555
```

---

## API Endpoints

### Authentication

| Method | Route | Description | Auth required |
|--------|-------|-------------|---------------|
| POST | `/register` | Create a new user account | No |
| POST | `/login` | Log in and start a session | No |
| DELETE | `/logout` | End the current session | Yes |
| GET | `/check_session` | Return the currently logged-in user | Yes |

#### POST `/register`
```json
{ "username": "alice", "email": "alice@example.com", "password": "secret123" }
```
Returns the new user object (201).

#### POST `/login`
```json
{ "username": "alice", "password": "secret123" }
```
Returns the user object (200) and sets a session cookie.

#### DELETE `/logout`
No body required. Clears the session (204).

#### GET `/check_session`
Returns the logged-in user object (200) or 401 if no session.

---

### Notes

All note endpoints require an active session. Users can only access their own notes.

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/notes` | Paginated list of the current user's notes |
| POST | `/notes` | Create a new note |
| GET | `/notes/<id>` | Get a single note by ID |
| PATCH | `/notes/<id>` | Update a note's title and/or content |
| DELETE | `/notes/<id>` | Delete a note |

#### GET `/notes`
Query parameters:
- `page` (default: 1)
- `per_page` (default: 10, max: 50)

```
GET /notes?page=1&per_page=10
```

Response:
```json
{
  "notes": [...],
  "total": 42,
  "page": 1,
  "pages": 5,
  "per_page": 10
}
```

#### POST `/notes`
```json
{ "title": "My note", "content": "Note body here." }
```
Returns the created note (201).

#### PATCH `/notes/<id>`
```json
{ "title": "Updated title" }
```
Returns the updated note (200). Both `title` and `content` are optional — send only what you want to change.

#### DELETE `/notes/<id>`
No body required. Returns empty body (204).

---

## HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK |
| 201 | Created |
| 204 | No Content (successful delete/logout) |
| 400 | Bad Request — missing required field |
| 401 | Unauthorized — not logged in or wrong credentials |
| 403 | Forbidden — trying to access another user's note |
| 404 | Not Found |
| 422 | Unprocessable Entity — validation error |

---

## Seed Users

After running `python seed.py`:

| Username | Password |
|----------|----------|
| alice | password123 |
| bob | password123 |
