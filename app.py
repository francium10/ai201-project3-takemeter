"""
app.py — TakeMeter deployment interface (stretch feature)

A simple Gradio app that loads your fine-tuned DistilBERT model and classifies
a new r/soccer post, showing the predicted label and the confidence for every class.

Setup:
    1. In the Colab notebook, run the final cell to save the model
       (trainer.save_model("takemeter_finetuned")), then download/zip the
       'takemeter_finetuned' folder.
    2. Place that folder next to this file:
           takemeter/
           ├── app.py
           └── takemeter_finetuned/   (config.json, model.safetensors, tokenizer files)
    3. pip install gradio transformers torch
    4. python app.py
       Open the printed localhost URL.

If the model folder isn't present, the app still launches in demo mode and tells
you what's missing.
"""

import os
import gradio as gr

MODEL_DIR = "takemeter_finetuned"

LABEL_DESCRIPTIONS = {
    "tactical": "Explains how/why football is played, with a mechanism or stat.",
    "opinion": "A sincere take with no real tactical or statistical backing.",
    "banter": "Humor, rivalry, sarcasm — the joke is the point.",
}

_classifier = None
_load_error = None


def _load_model():
    """Lazy-load the fine-tuned model. Returns (pipeline_or_None, error_or_None)."""
    global _classifier, _load_error
    if _classifier is not None or _load_error is not None:
        return _classifier, _load_error

    if not os.path.isdir(MODEL_DIR):
        _load_error = (
            f"Model folder '{MODEL_DIR}/' not found. Save your fine-tuned model "
            f"from the notebook (trainer.save_model('{MODEL_DIR}')) and place the "
            f"folder next to app.py."
        )
        return None, _load_error

    try:
        from transformers import (
            AutoTokenizer, AutoModelForSequenceClassification, TextClassificationPipeline,
        )
        tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
        model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
        _classifier = TextClassificationPipeline(
            model=model,
            tokenizer=tokenizer,
            top_k=None,           # return scores for all labels
            truncation=True,
            max_length=256,
        )
        return _classifier, None
    except Exception as e:  # noqa: BLE001
        _load_error = f"Failed to load model: {e}"
        return None, _load_error


def classify(post: str):
    """
    Classify a post. Returns:
        (predicted_label_markdown, confidence_dict_for_gr.Label)
    """
    if not post or not post.strip():
        return "Enter a post to classify.", {}

    clf, err = _load_model()
    if err:
        return f"⚠️ {err}", {}

    scores = clf(post.strip())[0]  # list of {label, score}
    confidences = {s["label"]: float(s["score"]) for s in scores}
    top_label = max(confidences, key=confidences.get)
    top_conf = confidences[top_label]

    desc = LABEL_DESCRIPTIONS.get(top_label, "")
    summary = (
        f"### Prediction: `{top_label}`  ·  {top_conf*100:.1f}% confident\n"
        f"_{desc}_"
    )
    return summary, confidences


EXAMPLES = [
    "City's build-up relies on the inverted fullback stepping into midfield, creating "
    "a 3-2 base that's almost impossible to press.",
    "Haaland is the most complete striker in the world right now and it's not close.",
    "Spurs winning a trophy? In this economy?",
    "United concede on the counter because both fullbacks push so high with no cover "
    "behind them; every transition there's space in the channels.",
    "United fans really logging on today like nothing happened",
]


def build_interface():
    with gr.Blocks(title="TakeMeter", theme=gr.themes.Soft()) as demo:
        gr.Markdown(
            "# ⚽ TakeMeter\n"
            "Classify an r/soccer post as **tactical**, **opinion**, or **banter** "
            "using your fine-tuned DistilBERT model. The bars show the model's "
            "confidence across all three labels."
        )

        with gr.Row():
            with gr.Column(scale=3):
                post_input = gr.Textbox(
                    label="Paste an r/soccer post or comment",
                    placeholder="e.g. City build through the inverted fullback to create a 3-2 base that is hard to press...",
                    lines=5,
                )
                classify_btn = gr.Button("Classify", variant="primary")
            with gr.Column(scale=2):
                prediction_md = gr.Markdown(label="Prediction")
                confidence_out = gr.Label(
                    label="Confidence by label",
                    num_top_classes=3,
                )

        gr.Examples(examples=[[e] for e in EXAMPLES], inputs=[post_input])

        classify_btn.click(
            fn=classify, inputs=[post_input],
            outputs=[prediction_md, confidence_out],
        )
        post_input.submit(
            fn=classify, inputs=[post_input],
            outputs=[prediction_md, confidence_out],
        )

    return demo


if __name__ == "__main__":
    build_interface().launch()
