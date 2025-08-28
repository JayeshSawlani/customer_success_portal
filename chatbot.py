import re
import openai

RULES = [
    # (pattern, response)
    (r"\b(onboard|onboarding|getting started)\b", 
     "It looks like you're getting started. Follow the guided steps on the Onboarding page."),
    (r"\b(reset|password|login)\b",
     "For login or password issues, please see the 'Account & Login' guide in the Knowledge Base, or create a ticket if you're locked out."),
    (r"\b(price|pricing|bill|billing|invoice)\b",
     "For billing questions, review the 'Billing & Plans' article in the Knowledge Base."),
    (r"\b(ticket|support|agent|help)\b",
     "You can create a new support ticket and an agent will follow up."),
    (r"\b(cancel|refund|return|close account)\b",
     "I'm sorry to hear that. Please review our Cancellation policy in the Knowledge Base and raise a ticket so we can assist further."),
    (r"\bslow|issue|bug|error|problem|not working\b",
     "Thanks for reporting. Please describe the steps to reproduce the issue and your expected result; you can also open a ticket for tracking."),
]

def reply_to(message: str) -> str:
    msg = message.lower()
    for pattern, response in RULES:
        if re.search(pattern, msg):
            return response
    return "I can help with onboarding, knowledge base help, tickets, billing queries, and more. How can I assist you today?"

def ask_bot(question):
    response = openai.Completion.create(
        model="text-davinci-003",
        prompt=question,
        max_tokens=100
    )
    return response.choices[0].text.strip()