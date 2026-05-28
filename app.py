from flask import request, session, make_response
from flask_restful import Resource
from config import app, api, db
from models import User, Note


# ---------- helpers ----------

def current_user():
    return db.session.get(User, session.get("user_id"))


def login_required(fn):
    """Decorator that returns 401 if no active session."""
    from functools import wraps

    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return {"error": "Unauthorized. Please log in."}, 401
        return fn(*args, **kwargs)

    return wrapper


# ---------- auth resources ----------

class Register(Resource):
    def post(self):
        data = request.get_json()
        try:
            user = User(
                username=data["username"],
                email=data["email"],
            )
            user.password = data["password"]
            db.session.add(user)
            db.session.commit()
            session["user_id"] = user.id
            return user.to_dict(), 201
        except KeyError as e:
            return {"error": f"Missing field: {e}"}, 400
        except ValueError as e:
            return {"error": str(e)}, 422
        except Exception:
            db.session.rollback()
            return {"error": "Username or email already taken."}, 422


class Login(Resource):
    def post(self):
        data = request.get_json()
        user = User.query.filter_by(username=data.get("username")).first()
        if not user or not user.authenticate(data.get("password", "")):
            return {"error": "Invalid username or password."}, 401
        session["user_id"] = user.id
        return user.to_dict(), 200


class Logout(Resource):
    @login_required
    def delete(self):
        session.pop("user_id", None)
        return {}, 204


class CheckSession(Resource):
    def get(self):
        user = current_user()
        if not user:
            return {"error": "No active session."}, 401
        return user.to_dict(), 200


# ---------- notes resources ----------

class NoteList(Resource):
    @login_required
    def get(self):
        page = request.args.get("page", 1, type=int)
        per_page = min(request.args.get("per_page", 10, type=int), 50)

        pagination = (
            Note.query.filter_by(user_id=session["user_id"])
            .order_by(Note.updated_at.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )

        return {
            "notes": [n.to_dict() for n in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
            "per_page": pagination.per_page,
        }, 200

    @login_required
    def post(self):
        data = request.get_json()
        try:
            note = Note(
                title=data["title"],
                content=data["content"],
                user_id=session["user_id"],
            )
            db.session.add(note)
            db.session.commit()
            return note.to_dict(), 201
        except KeyError as e:
            return {"error": f"Missing field: {e}"}, 400
        except ValueError as e:
            return {"error": str(e)}, 422


class NoteDetail(Resource):
    def _get_owned_note(self, note_id):
        """Return the note if it exists and belongs to the logged-in user."""
        note = db.session.get(Note, note_id)
        if not note:
            return None, ({"error": "Note not found."}, 404)
        if note.user_id != session.get("user_id"):
            return None, ({"error": "Forbidden."}, 403)
        return note, None

    @login_required
    def get(self, note_id):
        note, err = self._get_owned_note(note_id)
        if err:
            return err
        return note.to_dict(), 200

    @login_required
    def patch(self, note_id):
        note, err = self._get_owned_note(note_id)
        if err:
            return err
        data = request.get_json()
        try:
            if "title" in data:
                note.title = data["title"]
            if "content" in data:
                note.content = data["content"]
            db.session.commit()
            return note.to_dict(), 200
        except ValueError as e:
            db.session.rollback()
            return {"error": str(e)}, 422

    @login_required
    def delete(self, note_id):
        note, err = self._get_owned_note(note_id)
        if err:
            return err
        db.session.delete(note)
        db.session.commit()
        return {}, 204


# ---------- route registration ----------

api.add_resource(Register, "/register")
api.add_resource(Login, "/login")
api.add_resource(Logout, "/logout")
api.add_resource(CheckSession, "/check_session")
api.add_resource(NoteList, "/notes")
api.add_resource(NoteDetail, "/notes/<int:note_id>")


if __name__ == "__main__":
    app.run(debug=True, port=5555)
