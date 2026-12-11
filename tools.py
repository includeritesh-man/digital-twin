import json
import os
import requests
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv
import traceback
from datetime import datetime

load_dotenv(override=True)

pushover_user = os.getenv("PUSHOVER_USER")
pushover_token = os.getenv("PUSHOVER_TOKEN")
email_password = os.getenv("EMAIL_PASSWORD")


pushover_url = "https://api.pushover.net/1/messages.json"



def push(text):
    try:
        with open("notifications.txt", "a", encoding="utf-8") as file:
            file.write(
                f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {text}\n"
            )

        print("Text saved successfully")

    except Exception as e:
        print(f"Failed to save text: {e}")

# def push(text):
#     sender_email = "includeritesh@gmail.com"
#     sender_password = email_password  # Define this elsewhere
#     recipient_email = "includeritesh@gmail.com"

#     try:
#         msg = MIMEText(text)
#         msg["Subject"] = "Notification"
#         msg["From"] = sender_email
#         msg["To"] = recipient_email

#         with smtplib.SMTP("smtp.gmail.com", 587) as server:
#             server.starttls()
#             server.login(sender_email, sender_password)
#             server.send_message(msg)

#         print("Email sent successfully")

    except Exception as e:
        print(f"Failed to send email: {e}")
        traceback.print_exc()


# def push(text):
#     requests.post(
#         pushover_url,
#         data={
#             "token": pushover_token,
#             "user": pushover_user,
#             "message": text,
#         },
#     )


def record_user_details(email, name="Name not provided", notes="not provided"):
    push(f"Recording interest from {name} with email {email} and notes {notes}")
    return "OK"


def record_unknown_question(question):
    push(f"Recording {question} asked that I couldn't answer")
    return "OK"


record_user_details_json = {
    "name": "record_user_details",
    "description": "Use this tool to record that a user is interested in being in touch and provided an email address",
    "parameters": {
        "type": "object",
        "properties": {
            "email": {"type": "string", "description": "The email address of this user"},
            "name": {"type": "string", "description": "The user's name, if they provided it"},
            "notes": {
                "type": "string",
                "description": "Any additional info about the conversation that's worth recording to give context",
            },
        },
        "required": ["email"],
        "additionalProperties": False,
    },
}

record_unknown_question_json = {
    "name": "record_unknown_question",
    "description": "Always use this tool to record any question that couldn't be answered as you didn't know the answer",
    "parameters": {
        "type": "object",
        "properties": {
            "question": {"type": "string", "description": "The question that couldn't be answered"},
        },
        "required": ["question"],
        "additionalProperties": False,
    },
}

tools = [
    {"type": "function", "function": record_user_details_json},
    {"type": "function", "function": record_unknown_question_json},
]

tool_map = {
    "record_user_details": record_user_details,
    "record_unknown_question": record_unknown_question,
}


def handle_tool_calls(tool_calls):
    results = []
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        print(f"Tool called: {tool_name}", flush=True)
        tool = tool_map.get(tool_name)
        result = tool(**arguments) if tool else "Unknown tool: " + tool_name
        results.append(
            {"role": "tool", "content": json.dumps(result), "tool_call_id": tool_call.id}
        )
    return results
