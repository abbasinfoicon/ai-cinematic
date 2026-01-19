"""
Main entry point for Gradio app
Can be used for Hugging Face Spaces deployment
"""

import os
import sys

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__), "backend")
sys.path.insert(0, backend_path)

# Change to backend directory for imports
os.chdir(backend_path)

from gradio_app import demo

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", 7860)),
        share=os.getenv("GRADIO_SHARE", "false").lower() == "true"
    )
