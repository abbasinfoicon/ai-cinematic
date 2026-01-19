"""
Run Gradio app from backend directory
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from gradio_app import demo

if __name__ == "__main__":
    port = int(os.getenv("PORT", 7860))
    demo.launch(
        server_name="0.0.0.0",
        server_port=port,
        share=os.getenv("GRADIO_SHARE", "false").lower() == "true"
    )
