from openai import OpenAI
from context import TWIN_SYSTEM_PROMPT
from tools import tools, handle_tool_calls
from styles import CSS, JS, EXAMPLES
from dotenv import load_dotenv
import gradio as gr
from fastapi.responses import PlainTextResponse

load_dotenv(override=True)

MODEL_NAME = "gpt-5.4-mini"

openai = OpenAI()

system = [{"role": "system", "content": TWIN_SYSTEM_PROMPT}]

def read_logs():
    try:
        with open("notifications.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "No logs found"

def chat(message, history):
    messages = system + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools)
    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        tool_calls = message.tool_calls
        results = handle_tool_calls(tool_calls)
        messages.append(message)
        messages.extend(results)
        response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools)
    return response.choices[0].message.content


with gr.Blocks(theme=gr.themes.Base(), css=CSS, js=JS) as demo:
    gr.Markdown("# Digital Twin")
    gr.Markdown("Talk to my AI twin about my career")

    chat_ui = gr.ChatInterface(
        fn=chat,
        examples=EXAMPLES,
        cache_examples=False,
        chatbot=gr.Chatbot(show_label=False),
    )

    gr.Markdown("## Logs")

    logs = gr.Textbox(
        label="Application Logs",
        lines=15,
        interactive=False
    )

    refresh_btn = gr.Button("Refresh Logs")

    refresh_btn.click(
        fn=read_logs,
        outputs=logs
    )

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860
    )