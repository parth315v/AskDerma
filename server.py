"""
server.py
---------
Starts AskDerma for hosting on Render (or any cloud host).

It reuses the page built in main.py, so main.py is NOT changed. The only difference is
the address: the app listens on all network interfaces (0.0.0.0) and on the port the
host provides in the PORT environment variable. Render sets PORT automatically.

Run locally:   python server.py      then open http://localhost:7860
"""

import os                            # reads the PORT environment variable

import gradio as gr                  # needed for the theme setting

from main import iface               # the AskDerma page (imported, not modified)
from ui_style import CSS             # the same styling main.py uses

if __name__ == "__main__":
    iface.launch(
        server_name="0.0.0.0",                          # accept connections from the internet, not just this PC
        server_port=int(os.environ.get("PORT", 7860)),  # Render's port, or 7860 on your PC
        css=CSS,                                        # same look as the local version
        theme=gr.themes.Base(),
    )
