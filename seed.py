from app import create_app
from models import db, Ticket, KBArticle

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    # Knowledge Base sample articles
    kb_items = [
        ("Getting Started: Onboarding", 
         """
# Welcome to the Product
Follow these steps:
1. Create your account
2. Verify email
3. Complete profile
4. Explore dashboard

If you need help, open a ticket or use chat.
"""),
        ("Account & Login", 
         """
# Account & Login
**Reset password:** Use the 'Forgot Password' link on the login page.

**Two-factor auth:** Enable from Settings → Security.
"""),
        ("Billing & Plans", 
         """
# Billing & Plans
We offer Monthly and Annual plans. Invoices are available under **Billing**.
For assistance, contact support.
"""),
        ("Troubleshooting Slow Performance", 
         """
# Troubleshooting Performance
Try these steps:
- Clear cache
- Try another browser
- Check network speed
- If still slow, open a ticket with details
"""),
    ]

    for title, md in kb_items:
        db.session.add(KBArticle(title=title, content_md=md))

    # Sample tickets
    tickets = [
        Ticket(title="Unable to login after password reset", description="Reset link used, still cannot log in.", priority="High"),
        Ticket(title="Need help with onboarding step 3", description="Stuck on profile completion.", priority="Medium"),
        Ticket(title="Invoice not generated", description="No invoice for July.", priority="Low"),
    ]
    db.session.add_all(tickets)

    db.session.commit()
    print("Database initialized with sample data.")
