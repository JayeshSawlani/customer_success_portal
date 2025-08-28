import os
from dotenv import load_dotenv
import openai
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, Response, session
from markupsafe import Markup
from markdown import markdown
from models import db, Ticket, KBArticle, TicketComment, User
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_mail import Mail, Message

mail = Mail()
load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")

# 🔹 Hardcoded Admin Credentials
ADMIN_EMAIL = "jayeshsawlani123@gmail.com"
ADMIN_PASSWORD = "5200"


def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///app.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # 🔹 Email Config
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER', os.getenv('MAIL_USERNAME'))

    db.init_app(app)
    mail.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        db.create_all()

    @app.template_filter('md')
    def md(text):
        return Markup(markdown(text or ""))

    # ----------------- Landing Page -----------------
    @app.route("/")
    def home():
        return render_template("home.html")

    # ----------------- Admin Login -----------------
    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if request.method == "POST":
            email = request.form.get("email")
            password = request.form.get("password")
            if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
                session["is_admin"] = True
                flash("Welcome Admin!", "success")
                return redirect(url_for("admin_dashboard"))
            else:
                flash("Invalid Admin Credentials", "error")
        return render_template("admin_login.html")

    @app.route("/admin/dashboard")
    def admin_dashboard():
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        tickets = Ticket.query.all()
        users = User.query.all()
        return render_template("admin_dashboard.html", tickets=tickets, users=users)

    @app.route("/admin/logout")
    def admin_logout():
        session.pop("is_admin", None)
        flash("Admin logged out.", "success")
        return redirect(url_for("home"))

    # ----------------- User Auth -----------------
    @app.route("/signup", methods=["GET", "POST"])
    def signup():
        if request.method == "POST":
            email = request.form.get("email")
            name = request.form.get("name")
            password = request.form.get("password")

            if not email or not password:
                flash("Email and password required.", "error")
                return redirect(url_for("signup"))

            if User.query.filter_by(email=email).first():
                flash("Email already registered.", "error")
                return redirect(url_for("signup"))

            user = User(email=email, name=name)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Signup successful! Please login.", "success")
            return redirect(url_for("login"))

        return render_template("signup.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email")
            password = request.form.get("password")
            user = User.query.filter_by(email=email).first()
            if user and user.check_password(password):
                login_user(user)
                flash("Logged in successfully!", "success")
                return redirect(url_for("portal"))
            else:
                flash("Invalid email or password.", "error")
        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("Logged out.", "success")
        return redirect(url_for("home"))

    @app.route("/index")
    @login_required
    def index():
        return render_template("index.html")

    # ----------------- Portal Home -----------------
    @app.route("/portal")
    @login_required
    def portal():
        return render_template("index.html")

    # ----------------- Knowledge Base -----------------
    @app.route("/kb")
    def kb_list():
        articles = KBArticle.query.order_by(KBArticle.created_at.desc()).all()
        return render_template("kb.html", articles=articles)

    @app.route("/kb/<slug>")
    def kb_article(slug):
        article = KBArticle.query.filter_by(slug=slug).first_or_404()
        return render_template("kb_article.html", article=article)

    # ----------------- Onboarding -----------------
    @app.route("/onboarding")
    def onboarding():
        return render_template("onboarding.html")
    
    @app.route("/test-mail")
    def test_mail():
        try:
            msg = Message(
                subject="Flask Mail Test ✅",
                sender=app.config['MAIL_DEFAULT_SENDER'],  # ✅ FIX
                recipients=["jayeshsawlani123@gmail.com"],
                body="Hello Jayesh! 🎉 Your Flask mail setup is working."
            )
            mail.send(msg)
            return "✅ Mail sent successfully! Check your inbox."
        except Exception as e:
            return f"❌ Mail send failed: {e}"

    # ----------------- Tickets -----------------
    @app.route("/tickets")
    @login_required
    def tickets():
        tickets = Ticket.query.filter_by(user_id=current_user.id).order_by(Ticket.created_at.desc()).all()
        return render_template("tickets.html", tickets=tickets)

    @app.route("/tickets/new", methods=["GET", "POST"])
    @login_required
    def new_ticket():
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            priority = request.form.get("priority", "Medium")
            if not title:
                flash("Title is required.", "error")
                return redirect(url_for("new_ticket"))

            t = Ticket(title=title, description=description, priority=priority, user_id=current_user.id)
            db.session.add(t)
            db.session.commit()

            # Send confirmation email to user + copy to admin
            try:
                msg = Message(
                    subject=f"✅ Ticket Confirmation: {t.title}",
                    sender=app.config['MAIL_DEFAULT_SENDER'],  # ✅ FIX
                    recipients=[current_user.email],
                    cc=[ADMIN_EMAIL],  # ✅ Admin notified too
                    body=f"""
Hello {current_user.name or 'User'},

Your support ticket has been created successfully! 🎫

📌 Ticket Details:
- Title: {t.title}
- Priority: {t.priority}
- Status: {t.status}
- Created At: {t.created_at.strftime('%Y-%m-%d %H:%M')}

Our support team will review it soon and get back to you.

Thank you,  
Customer Success Portal
                    """
                )
                mail.send(msg)
            except Exception as e:
                print("❌ Email send failed:", e)

            flash("Ticket created and confirmation email sent.", "success")
            return redirect(url_for("tickets"))
        return render_template("new_ticket.html")

    @app.route("/tickets/<int:ticket_id>", methods=["GET", "POST"])
    @login_required
    def ticket_detail(ticket_id):
        ticket = Ticket.query.get_or_404(ticket_id)

        if request.method == "POST":
            comment_text = request.form.get("comment")
            if comment_text:
                c = TicketComment(ticket_id=ticket.id, user_id=current_user.id, text=comment_text)
                db.session.add(c)
                db.session.commit()
                flash("Comment added.", "success")
                return redirect(url_for("ticket_detail", ticket_id=ticket.id))

            new_status = request.form.get("status")
            if new_status in ("Open", "In Progress", "Closed"):
                ticket.status = new_status
                ticket.updated_at = datetime.utcnow()
                db.session.commit()
                try:
                    msg = Message(
                        subject=f"Ticket Updated: {ticket.title}",
                        sender=app.config['MAIL_DEFAULT_SENDER'],  # ✅ FIX
                        recipients=[current_user.email],
                        body=f"Your ticket '{ticket.title}' status changed to {ticket.status}."
                    )
                    mail.send(msg)
                except Exception as e:
                    print("Email send failed:", e)
                flash("Ticket updated.", "success")
            return redirect(url_for("ticket_detail", ticket_id=ticket.id))

        comments = TicketComment.query.filter_by(ticket_id=ticket.id).order_by(TicketComment.created_at.asc()).all()
        return render_template("ticket_detail.html", ticket=ticket, comments=comments)

    # ----------------- Export Tickets -----------------
    @app.route("/admin/export")
    def export_tickets():
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))

        tickets = Ticket.query.all()
        si = []
        si.append(["ID", "Title", "Status", "Priority", "Created At"])
        for t in tickets:
            si.append([t.id, t.title, t.status, t.priority, t.created_at])

        def generate():
            for row in si:
                yield ",".join(str(x) for x in row) + "\n"

        return Response(generate(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment;filename=tickets.csv"})

    # ----------------- Chatbot -----------------
    @app.route("/chat")
    def chat():
        return render_template("chat.html")

    @app.route("/api/chat", methods=["POST"])
    def api_chat():
        data = request.get_json(force=True) or {}
        user_msg = (data.get("message") or "").strip()
        if not user_msg:
            return jsonify({"reply": "Please type a message so I can help."})

        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant for a Customer Success Portal. You help with onboarding, knowledge base, and support tickets."},
                    {"role": "user", "content": user_msg}
                ],
                max_tokens=300,
                temperature=0.7
            )
            ai_reply = response.choices[0].message["content"]
        except Exception as e:
            print("OpenAI API error:", e)
            ai_reply = "⚠️ Sorry, I couldn’t process your request. Please try again later."

        links = [
            ('Onboarding', url_for("onboarding")),
            ('Knowledge Base', url_for("kb_list")),
            ('Create Ticket', url_for("new_ticket")),
        ]
        link_str = " | ".join([f"<a href='{u}'>{t}</a>" for t, u in links])
        reply_html = f"{ai_reply}<br><small>{link_str}</small>"

        return jsonify({"reply": reply_html})

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
