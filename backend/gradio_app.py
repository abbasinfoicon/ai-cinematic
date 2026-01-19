"""
Gradio UI for Google Veo Video Generation
Provides a clean, Flow-like interface for video generation
Can be deployed to Hugging Face Spaces
"""

import os
import gradio as gr
from services.veo_generator import VeoGenerator
from services.flow_video_pipeline import FlowVideoPipeline
import asyncio

# Initialize generators
veo_generator = VeoGenerator()
flow_pipeline = FlowVideoPipeline()


def generate_video_sync(
    prompt: str,
    duration: int,
    resolution: str,
    aspect_ratio: str,
    style: str,
    reference_image=None,
    negative_prompt: str = ""
):
    """Synchronous wrapper for async Veo generation"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        reference_images = []
        if reference_image:
            reference_images = [reference_image.name]
        
        result = loop.run_until_complete(
            veo_generator.text_to_video(
                prompt=prompt,
                duration=duration,
                resolution=resolution,
                aspect_ratio=aspect_ratio,
                style=style,
                reference_images=reference_images if reference_images else None,
                negative_prompt=negative_prompt if negative_prompt else None
            )
        )
        
        loop.close()
        
        return result.get("videoUrl") or result.get("videoPath")
    except Exception as e:
        return f"Error: {str(e)}"


def generate_flow_video_sync(
    prompt: str,
    genre: str,
    mood: str,
    style: str,
    duration_minutes: int
):
    """Synchronous wrapper for Flow pipeline"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        result = loop.run_until_complete(
            flow_pipeline.process_prompt(
                prompt=prompt,
                genre=genre,
                mood=mood,
                style=style,
                target_duration_minutes=duration_minutes
            )
        )
        
        loop.close()
        
        return f"Project created: {result.get('projectId')}. Check preview at /flow/preview/{result.get('projectId')}"
    except Exception as e:
        return f"Error: {str(e)}"


# Create Gradio interface
with gr.Blocks(title="AI Cinematic Video Generator") as demo:
    gr.Markdown(
        """
        # 🎬 AI Cinematic Video Generator
        
        Create cinematic videos from text using Google Veo and AI-powered storytelling.
        
        **Features:**
        - Text-to-Video (Google Veo)
        - Image-to-Video
        - Flow-style Cinematic Storytelling
        - Character Consistency
        - Realistic Voices
        """
    )
    
    with gr.Tabs():
        # Tab 1: Google Veo Text-to-Video
        with gr.Tab("🎥 Google Veo"):
            with gr.Row():
                with gr.Column(scale=2):
                    prompt_input = gr.Textbox(
                        label="Video Prompt",
                        placeholder="A farmer's struggle during drought. The story follows Ramesh, a middle-aged farmer, as he faces the worst drought in decades...",
                        lines=5,
                        value=""
                    )
                    
                    with gr.Row():
                        duration = gr.Slider(
                            minimum=5,
                            maximum=60,
                            value=10,
                            step=5,
                            label="Duration (seconds)"
                        )
                        resolution = gr.Dropdown(
                            choices=["720p", "1080p", "4K"],
                            value="1080p",
                            label="Resolution"
                        )
                    
                    with gr.Row():
                        aspect_ratio = gr.Dropdown(
                            choices=["16:9", "9:16", "1:1"],
                            value="16:9",
                            label="Aspect Ratio"
                        )
                        style = gr.Dropdown(
                            choices=["cinematic", "realistic", "artistic", "documentary"],
                            value="cinematic",
                            label="Style"
                        )
                    
                    reference_image = gr.File(
                        label="Reference Image (Optional)",
                        file_types=["image"],
                        type="filepath"
                    )
                    
                    negative_prompt = gr.Textbox(
                        label="Negative Prompt (What to avoid)",
                        placeholder="blurry, low quality, distorted",
                        lines=2
                    )
                    
                    generate_btn = gr.Button("Generate Video", variant="primary", size="lg")
                
                with gr.Column(scale=1):
                    video_output = gr.Video(
                        label="Generated Video",
                        height=400
                    )
                    
                    status_output = gr.Textbox(
                        label="Status",
                        interactive=False
                    )
            
            generate_btn.click(
                fn=generate_video_sync,
                inputs=[prompt_input, duration, resolution, aspect_ratio, style, reference_image, negative_prompt],
                outputs=[video_output],
                show_progress=True
            )
        
        # Tab 2: Flow-style Cinematic Storytelling
        with gr.Tab("📖 Flow-Style Storytelling"):
            with gr.Row():
                with gr.Column(scale=2):
                    story_prompt = gr.Textbox(
                        label="Story Prompt",
                        placeholder="A farmer's struggle during drought. The story follows Ramesh, a middle-aged farmer...",
                        lines=8,
                        value=""
                    )
                    
                    with gr.Row():
                        genre = gr.Dropdown(
                            choices=["cinematic", "sad", "emotional", "realistic", "documentary"],
                            value="cinematic",
                            label="Genre"
                        )
                        mood = gr.Dropdown(
                            choices=["neutral", "melancholic", "hopeful", "tense", "peaceful"],
                            value="neutral",
                            label="Mood"
                        )
                    
                    with gr.Row():
                        story_style = gr.Dropdown(
                            choices=["cinematic", "documentary", "artistic", "realistic"],
                            value="cinematic",
                            label="Style"
                        )
                        story_duration = gr.Slider(
                            minimum=10,
                            maximum=40,
                            value=20,
                            step=5,
                            label="Duration (minutes)"
                        )
                    
                    flow_generate_btn = gr.Button("Create Cinematic Story", variant="primary", size="lg")
                
                with gr.Column(scale=1):
                    flow_output = gr.Textbox(
                        label="Result",
                        lines=10,
                        interactive=False
                    )
            
            flow_generate_btn.click(
                fn=generate_flow_video_sync,
                inputs=[story_prompt, genre, mood, story_style, story_duration],
                outputs=[flow_output],
                show_progress=True
            )
        
        # Tab 3: Image-to-Video
        with gr.Tab("🖼️ Image-to-Video"):
            with gr.Row():
                with gr.Column(scale=1):
                    image_input = gr.Image(
                        label="Reference Image",
                        type="filepath"
                    )
                    
                    image_prompt = gr.Textbox(
                        label="Prompt (Optional)",
                        placeholder="Animate this image with slow camera movement...",
                        lines=3
                    )
                    
                    img_duration = gr.Slider(
                        minimum=5,
                        maximum=30,
                        value=10,
                        step=5,
                        label="Duration (seconds)"
                    )
                    
                    img_generate_btn = gr.Button("Generate Video from Image", variant="primary")
                
                with gr.Column(scale=1):
                    img_video_output = gr.Video(
                        label="Generated Video",
                        height=400
                    )
            
            def generate_from_image(image_path, prompt, duration):
                try:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    result = loop.run_until_complete(
                        veo_generator.image_to_video(
                            image_path=image_path,
                            prompt=prompt if prompt else None,
                            duration=duration
                        )
                    )
                    
                    loop.close()
                    return result.get("videoUrl") or result.get("videoPath")
                except Exception as e:
                    return f"Error: {str(e)}"
            
            img_generate_btn.click(
                fn=generate_from_image,
                inputs=[image_input, image_prompt, img_duration],
                outputs=[img_video_output],
                show_progress=True
            )


if __name__ == "__main__":
    # For local development
    import os
    port = int(os.getenv("PORT", 7860))
    demo.launch(
        server_name="0.0.0.0",
        server_port=port,
        share=os.getenv("GRADIO_SHARE", "false").lower() == "true",
        theme=gr.themes.Soft()
    )
