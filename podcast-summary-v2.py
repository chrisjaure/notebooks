import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import io
    import json
    from pathlib import Path
    from urllib.parse import urlsplit

    import marimo as mo
    from google import genai
    from google.genai import types
    from PIL import Image

    # Initialize Google GenAI client (uses GEMINI_API_KEY env variable)
    client = genai.Client()
    return Image, Path, client, io, json, mo, types, urlsplit


@app.cell
def _(Path, io, json, urlsplit):
    def save_podcast_note(title, source_url, summary, generated_image, notes_root=None):
        """Save a reviewed podcast summary and infographic without overwriting files."""
        created_paths = []

        try:
            title = title.strip()
            if not title:
                raise ValueError("Enter an episode title.")
            if (
                title in {".", ".."}
                or "/" in title
                or "\\" in title
                or any(ord(char) < 32 or ord(char) == 127 for char in title)
                or any(char in title for char in "[]|#")
            ):
                raise ValueError(
                    "The title contains characters that cannot be used safely in a page or image link."
                )

            source_url = source_url.strip()
            parsed_url = urlsplit(source_url)
            if (
                parsed_url.scheme not in {"http", "https"}
                or not parsed_url.hostname
                or any(ord(char) < 32 or ord(char) == 127 for char in source_url)
            ):
                raise ValueError("Enter a valid HTTP or HTTPS source URL.")

            if not summary or not summary.strip():
                raise ValueError("There is no reviewed summary to save.")
            if generated_image is None or not hasattr(generated_image, "save"):
                raise ValueError("There is no generated infographic to save.")

            if notes_root is None:
                notes_root = Path(__file__).resolve().parent.parent / "notes"
            notes_root = Path(notes_root).resolve()
            resources_dir = notes_root / "Resources"
            infographic_dir = resources_dir / "infographics"
            if not notes_root.is_dir():
                raise ValueError(f"Notes directory not found: {notes_root}")
            if not resources_dir.is_dir() or resources_dir.resolve().parent != notes_root:
                raise ValueError(f"Expected Resources directory under {notes_root}")
            if (
                not infographic_dir.is_dir()
                or infographic_dir.resolve().parent != resources_dir.resolve()
            ):
                raise ValueError(f"Expected infographics directory under {resources_dir}")

            image_path = infographic_dir / f"{title}.png"
            page_path = resources_dir / f"{title}.md"
            image_buffer = io.BytesIO()
            generated_image.save(image_buffer, format="PNG")
            image_bytes = image_buffer.getvalue()
            if not image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError("The generated infographic could not be encoded as PNG.")

            page_text = (
                "---\n"
                f"source: {json.dumps(source_url, ensure_ascii=False)}\n"
                "tags: podcast\n"
                "---\n\n"
                f"![[Resources/infographics/{title}.png]]\n\n"
                f"{summary.strip()}\n"
            )

            outputs = (
                (image_path, image_bytes),
                (page_path, page_text.encode("utf-8")),
            )
            for path, content in outputs:
                with path.open("xb") as output_file:
                    created_paths.append(path)
                    output_file.write(content)

            return f"Saved page: {page_path}\nSaved infographic: {image_path}"
        except Exception as error:  # noqa: BLE001 - return failures to the UI after rollback
            for path in reversed(created_paths):
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    pass
            return f"Save failed: {error}"

    return (save_podcast_note,)


@app.cell
def _(mo):
    mo.md("""
    # ConceptSketch: Podcast & Article Infographic Generator

    Instantly transform your articles and podcasts into structured summaries and playful infographics.
    """)


@app.cell
def node1(mo):
    # Node 1: User Input
    transcript_input = mo.ui.text_area(
        label="Podcast Transcript / Article Content",
        placeholder="Paste your transcript or article text here...",
        full_width=True,
        rows=15,
    ).form(submit_button_label="Generate Summary & Infographic")
    summary_input = mo.ui.text_area(
        label="Summary",
        placeholder="Paste your summary text here...",
        full_width=True,
        rows=15,
    ).form(submit_button_label="Generate Infographic")
    mo.ui.tabs(
        {
            "I have a transcript": transcript_input,
            "I have a summary": summary_input,
        }
    )
    return summary_input, transcript_input


@app.cell
def _():
    # Assets / Templates from DAG
    output_template = """
    ## Core Insight
    <!--
    One sentence: What is the fundamental truth about human nature discovered in this episode?
    -->

    ## Ground Truth
    <!--
    One or two sentences: Who was the researcher, what did they produce, and why was it important?
    -->

    ### Theory
    <!--
    Identify and summarize the overarching cognitive systems, theories, or structural metaphors. Map out the system and how it explains human behavior beyond a single study. Use a structure that is appropriate for the theory. Strive for readability by including focused and relevant information that a human reader can quickly understand.
    -->

    ### Data
    <!--
    Identify the landmark studies, clinical research, or scientific frameworks that prove the core insight. Identify the distinct, named metrics, mechanisms, or behavioral principles discovered by the researchers (mirroring a study's key findings).

    For each mechanism, use a main bullet point with bold text, followed by specific nested sub-bullets:
    - **Name of Mechanism/Core Concept**: Define the psychological mechanism, bias, or cultural phenomenon in one clear sentence using terminology from the podcast.
    - *The Evidence:* The laboratory experiment, historical event, data set, or real-world case study used to demonstrate it. Use validating details, quotes, and examples, not generic descriptions.
    - *The Insight:* The counter-intuitive takeaway, metric surge, or unexpected human behavior that shatters conventional wisdom.

    For the name of the mechanism or core concept, use terms and language from the podcast. Don't fabricate names. Strive for readability.
    -->

    ## Researcher's Lens
    <!--
    If applicable, capture the personal story, confession, or realization the researcher shared about their own life. Two paragraphs:
    1. What was their personal struggle or behavioral loop?
    2. How did their own scientific framework help them realize they were falling prey to the phenomenon?
    -->

    ## Key Quotes
    <!-- Find 2-3 key quotes that exemplify the main theme -->
      > 

    ## Practical Tips
    <!-- How can I apply this to my life. 3-5 bullet points. -->

    ## Resonance
    <!--
    First paragraph: How does this scientific data support, clarify, or re-frame my Stoic principles? Second paragraph: How does this scientific data support, clarify, or re-frame my personalist philosophical principles?

    Be objective.
    -->
    """

    styleguide = """
    'Playful and human-styled' design aesthetic.

    A whimsical, hand-drawn educational infographic poster on textured, cream-colored recycled paper, blending ink linework, colored pencil textures, and soft watercolor washes. The design has a warm, human, playful aesthetic with clean visual hierarchy, hand-lettered typography, dashed connector lines, and charming character doodles.

    This style should be characterized by an organic, hand-drawn feel, featuring soft lines, rounded shapes, and a warm, vibrant color palette. Incorporate friendly and approachable typography along with whimsical, stylized illustrations of people and icons. The overall mood should be creative, inviting, and expressive, avoiding a cold or overly formal corporate look.

    **Overall Aesthetic & Mood:**
    Organic, tactile, hand-drawn editorial illustration; slight watercolor blooms, visible pencil grain, imperfect ink outlines, approachable and inspiring tone, high legibility with balanced negative space.

    **Special Considerations:**
    Imagine the reader's eye movements. The flow should be intuitive and your illustration should not contain unnecessary or confusing connector lines. 

    Aspect ratio=1:1
    """
    return output_template, styleguide


@app.cell
def node2(client, mo, output_template, summary_input, transcript_input, types):
    # Node 2: Summarize Podcast
    if transcript_input.value:
        with mo.status.spinner(title="Step 1: Summarizing content..."):
            _summary_response = client.models.generate_content(
                model="gemini-4-neon",
                contents=f"""
                OBJECTIVE: Analyze and summarize `input` strictly following the structure of template.

                TASKS:
                - Analyze `input` thoroughly.
                - Format the final output precisely according to the template provided below. Ensure every section of the template is addressed using details from the content.

                CONSTRAINTS:
                - Use em-dashes sparingly (one every 300 words max).

                <input>{transcript_input.value}</input>
                <template>{output_template}</template>
                """,
                config=types.GenerateContentConfig(
                    system_instruction="You are an expert research assistant working as part of an AI system. Provide direct structured output without preamble.",
                    thinking_config=types.ThinkingConfig(
                        thinking_level=types.ThinkingLevel.HIGH
                    ),
                    # Opt out of implicit caching (1.25x cache-write rate from
                    # Jan 12, 2027). The SDK hoists this to the top-level
                    # cacheControl field of the generateContent request.
                    cache_control=types.RequestCacheControl(
                        mode=types.RequestCacheControlMode.OFF
                    ),
                ),
            )
            summary_text = _summary_response.text
    elif summary_input.value:
        summary_text = summary_input.value
    else:
        mo.stop(True)
    return (summary_text,)


@app.cell
def _(mo, summary_text):
    summary_text_edited = mo.ui.code_editor(
        language="markdown", value=summary_text, label="Summary Text"
    ).form(submit_button_label="Create Visual Prompt")
    summary_text_edited
    return (summary_text_edited,)


@app.cell
def node3(client, mo, styleguide, summary_text_edited, types):
    # Node 3: Synthesize Content
    mo.stop(not summary_text_edited.value)

    with mo.status.spinner(title="Step 2: Synthesizing visual prompt..."):
        _prompt_response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=f"""
            OBJECTIVE: Analyze `content` to create a detailed visual description for a playful, human-styled infographic.

            CONSTRAINTS:
            - Use visual metaphors mentioned in the content.
            - Don't use specific case studies.
            - Follow `styleguide`.

            OUTPUT FORMAT: Provide a descriptive prompt intended for an image generation tool. You are done when you have provided both the summary and the visual description.

            <content>{summary_text_edited.value}</content>
            <styleguide>{styleguide}</styleguide>
            """,
            config=types.GenerateContentConfig(
                cache_control=types.RequestCacheControl(
                    mode=types.RequestCacheControlMode.OFF
                ),
            ),
        )
        visual_prompt = _prompt_response.text
    return (visual_prompt,)


@app.cell
def _(mo, visual_prompt):
    visual_prompt_edited = mo.ui.code_editor(
        language="markdown", value=visual_prompt, label="Visual Prompt"
    ).form(submit_button_label="Create Infographic")
    visual_prompt_edited
    return (visual_prompt_edited,)


@app.cell
def node4(Image, client, io, mo, types, visual_prompt_edited):
    # Node 4: Design Infographic
    mo.stop(not visual_prompt_edited.value)

    with mo.status.spinner(title="Step 3: Designing Infographic..."):
        _image_result = client.models.generate_content(
            model="gemini-3-pro-image",
            contents=f"""
            OBJECTIVE: Generate a high-quality, detailed infographic that visually summarizes the key themes and concepts provided in `visual_prompt`.

            CONSTRAINTS:
            - Number of Images: Exactly one

            COMPOSITION & STYLE:
            - Create the infographic based on the specific details and instructions found in `visual_prompt`.
            - Translate the main ideas and summary points into a cohesive visual narrative. 
            - The layout should be logically organized, using decorative elements, soft-edged containers, and illustrative arrows to guide the viewer through the information.
            - Each visual element should reinforce the core concepts mentioned in the visual prompt, ensuring the final output is both informative and visually engaging.

            IMPORTANT: Generate exactly one image.
            <visual_prompt>{visual_prompt_edited.value}</visual_prompt>
            """,
            config=types.GenerateContentConfig(
                response_modalities=[types.Modality.IMAGE],
                image_config=types.ImageConfig(
                    aspect_ratio="1:1",
                ),
                cache_control=types.RequestCacheControl(
                    mode=types.RequestCacheControlMode.OFF
                ),
            ),
        )

        generated_image = None
        for _part in _image_result.parts:
            if _part.inline_data:
                generated_image = Image.open(io.BytesIO(_part.as_image().image_bytes))
                break
    return (generated_image,)


@app.cell
def _(generated_image, mo, summary_text_edited):
    mo.vstack(
        [
            mo.md("# Output Summary"),
            mo.image(src=generated_image),
            mo.md(summary_text_edited.value),
        ]
    )


@app.cell
def _(generated_image, mo, save_podcast_note, summary_text_edited):
    episode_title = mo.ui.text(
        label="Episode title",
        placeholder="Enter the title used for the page and infographic filename",
        full_width=True,
    )
    source_url = mo.ui.text(
        kind="url",
        label="Source URL",
        placeholder="https://...",
        full_width=True,
    )
    save_button = mo.ui.button(
        label="Save page and infographic",
        kind="success",
        on_click=lambda _: save_podcast_note(
            episode_title.value,
            source_url.value,
            summary_text_edited.value,
            generated_image,
        ),
    )
    mo.vstack(
        [
            mo.md("## Save to notes"),
            episode_title,
            source_url,
            save_button,
        ]
    )
    return (save_button,)


@app.cell
def _(mo, save_button):
    status = f"Save status:\n{save_button.value}" if save_button.value else ""
    mo.plain_text(status)


if __name__ == "__main__":
    app.run()
