"""
ui/gradio_ui.py
─────────────────────────────────────────────────────────────────────────────
Gradio web interface for DriveLegal.

Install: pip install gradio
Run:     python main.py --web
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations
import sys

from ..modules.intent import handle
from .renderer import render

EXAMPLES = [
    "Fine for drunk driving in Delhi",
    "Challan for no helmet in Bengaluru for bike",
    "Speed limit on national highway for car",
    "Fine for speeding in California",
    "Emergency numbers in Singapore",
    "What documents do I need in Germany?",
    "All violations in UAE",
    "Traffic laws overview in Australia",
    "How to pay challan online in Maharashtra?",
    "Which countries are supported?",
]


def launch(host: str = "0.0.0.0", port: int = 7860) -> None:
    try:
        import gradio as gr
    except ImportError:
        print("Gradio not installed. Run:  pip install gradio")
        sys.exit(1)

    def chat(message: str, history: list) -> tuple[str, list]:
        if not message.strip():
            return "", history
        response = handle(message)
        reply    = render(response)
        history.append((message, reply))
        return "", history

    with gr.Blocks(
        title="DriveLegal — AI Traffic Law Assistant",
        theme=gr.themes.Soft(primary_hue="teal"),
        css=".chatbot {font-family: monospace;}"
    ) as demo:
        gr.Markdown(
            "# 🚦 DriveLegal\n"
            "**AI-Powered Traffic Law & Challan Calculator**  |  "
            "*Road Safety Hackathon 2026 — IIT Madras (CoERS, RBG Labs)*\n\n"
            "> Works fully **offline** — no internet needed for core queries."
        )

        chatbot = gr.Chatbot(height=480, label="DriveLegal Assistant")

        with gr.Row():
            msg_box = gr.Textbox(
                placeholder="e.g. 'Fine for no helmet in Karnataka' or 'Speed limit on NH for bike'",
                label="Your query", scale=5,
            )
            send_btn = gr.Button("Ask 🚦", variant="primary", scale=1)

        gr.Examples(examples=EXAMPLES, inputs=msg_box, label="Try an example")

        send_btn.click(chat, [msg_box, chatbot], [msg_box, chatbot])
        msg_box.submit(chat, [msg_box, chatbot], [msg_box, chatbot])

    demo.launch(server_name=host, server_port=port, share=False)
