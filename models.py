from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(120))
    password_hash = db.Column(db.String(200), nullable=False)   # 🔹 store hashed password

    # Relationship: one user → many tickets, comments
    tickets = db.relationship("Ticket", backref="user", lazy=True)
    comments = db.relationship("TicketComment", backref="user", lazy=True)

    def set_password(self, password):
        """Hashes and stores the password"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verifies the password against the hash"""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.email}>"


class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default="Open")
    priority = db.Column(db.String(50), default="Medium")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 🔑 Each ticket belongs to a specific user
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    # Relationship: one ticket → many comments
    comments = db.relationship("TicketComment", backref="ticket", lazy=True)


class KBArticle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class TicketComment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey("ticket.id"), nullable=False)

    # 🔑 Comment also belongs to a user
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
