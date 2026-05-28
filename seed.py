from config import app, db
from models import User, Note

with app.app_context():
    print("Clearing existing data...")
    Note.query.delete()
    User.query.delete()
    db.session.commit()

    print("Seeding users...")
    alice = User(username="alice", email="alice@example.com")
    alice.password = "password123"

    bob = User(username="bob", email="bob@example.com")
    bob.password = "password123"

    db.session.add_all([alice, bob])
    db.session.commit()

    print("Seeding notes...")
    notes = [
        Note(title="Meeting agenda", content="Discuss Q3 roadmap and OKRs.", user_id=alice.id),
        Note(title="Grocery list", content="Milk, eggs, bread, avocados.", user_id=alice.id),
        Note(title="Book recommendations", content="Atomic Habits, Deep Work, The Pragmatic Programmer.", user_id=alice.id),
        Note(title="Workout plan", content="Monday: chest. Wednesday: back. Friday: legs.", user_id=bob.id),
        Note(title="Project ideas", content="Build a CLI habit tracker. Try Rust for a weekend.", user_id=bob.id),
    ]
    db.session.add_all(notes)
    db.session.commit()

    print(f"Done! Seeded {User.query.count()} users and {Note.query.count()} notes.")
