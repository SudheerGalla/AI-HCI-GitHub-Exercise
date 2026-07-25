from __future__ import annotations

import json
from dataclasses import dataclass

from cloudmentor.app_core import CloudMentorApplication
from cloudmentor.config import CloudMentorConfig
from cloudmentor.models import CLF_C02_DOMAINS

try:
    import gradio as gr
except ImportError:  # pragma: no cover - exercised in dependency-limited environments
    gr = None


LEARNING_MODES = ["Ask AWS questions", "Explain concept", "Compare services", "Exam review"]
DIFFICULTIES = ["Beginner", "Intermediate", "Exam review"]
EXPLANATION_LENGTHS = ["Concise", "Detailed", "Step-by-step"]
SUGGESTED_QUESTIONS = [
    "What is the AWS shared responsibility model?",
    "What are the AI services AWS offers?",
    "Which CLF-C02 domain covers AWS Budgets and Cost Explorer?",
    "Compare AWS Budgets and AWS Cost Explorer for a beginner.",
    "What does the Cloud Practitioner exam guide say about in-scope services?",
]
CHATBOT_ROLES = {"user", "assistant", "system"}


@dataclass(slots=True)
class FallbackApp:
    config: CloudMentorConfig
    is_gradio: bool = False

    def launch(self, server_name: str = "127.0.0.1", server_port: int = 7860) -> None:
        from cloudmentor.ui.local_server import run_local_server

        run_local_server(self.config, host=server_name, port=server_port)


def _chat_message(role: str, content: object) -> dict[str, str]:
    safe_role = role if role in CHATBOT_ROLES else "assistant"
    return {"role": safe_role, "content": _plain_chat_content(content)}


def _plain_chat_content(content: object) -> str:
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        if "text" in content:
            return _plain_chat_content(content["text"])
        if "content" in content:
            return _plain_chat_content(content["content"])
    if isinstance(content, list | tuple):
        return "\n".join(filter(None, (_plain_chat_content(item) for item in content)))
    try:
        return _plain_chat_content(content.text)
    except AttributeError:
        pass
    try:
        return _plain_chat_content(content.content)
    except AttributeError:
        pass
    return str(content)


def _normalize_chat_history(history: object) -> list[dict[str, str]]:
    if not history or not isinstance(history, list | tuple):
        return []

    messages: list[dict[str, str]] = []
    for item in history:
        if isinstance(item, dict) and "role" in item and "content" in item:
            messages.append(_chat_message(str(item["role"]), item["content"]))
            continue
        if isinstance(item, list | tuple) and len(item) == 2:
            user_message, assistant_message = item
            if user_message is not None:
                messages.append(_chat_message("user", user_message))
            if assistant_message is not None:
                messages.append(_chat_message("assistant", assistant_message))
    return messages


def create_app(config: CloudMentorConfig | None = None):
    config = config or CloudMentorConfig.from_env()
    if gr is None:
        return FallbackApp(config)

    app_service = CloudMentorApplication(config)

    with gr.Blocks(title="CloudMentor AI") as demo:
        gr.Markdown(
            "# CloudMentor AI\n"
            "Local AWS Certified Cloud Practitioner CLF-C02 study assistant. "
            "**Privacy:** do not enter AWS credentials, tokens, account numbers, or personal information."
        )
        status = gr.Markdown("Ready in local mode.")
        last_message_id = gr.State(value=None)
        current_question = gr.State(value={})

        with gr.Row():
            with gr.Column(scale=2):
                chatbot = gr.Chatbot(label="Chat history", height=420)
                question = gr.Textbox(
                    label="Question",
                    placeholder="Ask about AWS Cloud Practitioner topics...",
                    lines=3,
                    max_lines=5,
                )
                with gr.Row():
                    send = gr.Button("Send", variant="primary")
                    cancel = gr.Button("Cancel")
                    clear = gr.Button("Clear conversation")
                suggested = gr.Dropdown(
                    label="Suggested questions",
                    choices=SUGGESTED_QUESTIONS,
                    value=SUGGESTED_QUESTIONS[0],
                )
            with gr.Column(scale=1):
                mode = gr.Radio(LEARNING_MODES, value=LEARNING_MODES[0], label="Learning mode")
                domain = gr.Dropdown(CLF_C02_DOMAINS, value="All Domains", label="CLF-C02 domain")
                difficulty = gr.Radio(DIFFICULTIES, value=DIFFICULTIES[0], label="Difficulty")
                explanation = gr.Radio(
                    EXPLANATION_LENGTHS, value=EXPLANATION_LENGTHS[0], label="Explanation length"
                )
                sources = gr.JSON(label="Retrieved sources and details")
                with gr.Group():
                    gr.Markdown("## Feedback")
                    rating = gr.Radio(["Helpful", "Not helpful"], label="Rating", value="Helpful")
                    comment = gr.Textbox(label="Comment", lines=2)
                    feedback_button = gr.Button("Save feedback")

        with gr.Row():
            with gr.Column():
                gr.Markdown("## Practice quiz")
                quiz_topic = gr.Textbox(label="Optional topic hint", placeholder="Example: shared responsibility")
                quiz_button = gr.Button("Generate practice question")
                quiz_question = gr.Markdown(label="Question")
                quiz_answer = gr.Radio(["A", "B", "C", "D"], label="Answer")
                quiz_submit = gr.Button("Submit answer")
                quiz_result = gr.Markdown(label="Quiz result")
            with gr.Column():
                gr.Markdown("## Progress dashboard")
                refresh_progress = gr.Button("Refresh progress")
                progress = gr.JSON(label="Local learner progress")

        def choose_suggestion(value: str) -> str:
            return value

        def ask(
            message: str,
            history: object,
            selected_mode: str,
            selected_domain: str,
            selected_difficulty: str,
            selected_explanation: str,
        ):
            chat_history = _normalize_chat_history(history)
            message = (message or "").strip()
            if not message:
                return chat_history, "", [], "Enter a question first.", None

            try:
                result = app_service.ask(
                    message,
                    mode=selected_mode,
                    domain=selected_domain,
                    difficulty=selected_difficulty,
                    explanation_length=selected_explanation,
                )
                chat_history.extend(
                    [
                        _chat_message("user", message),
                        _chat_message("assistant", result["answer"]),
                    ]
                )
                return (
                    chat_history,
                    "",
                    result["retrieval_details"],
                    "Ready.",
                    result["message_id"],
                )
            except Exception as exc:
                return chat_history, message, [], f"Error: {exc}", None

        def clear_chat():
            result = app_service.clear_conversation()
            return [], result["status"], [], None

        def make_quiz(selected_domain: str, selected_difficulty: str, topic_hint: str):
            question_data = app_service.create_quiz(
                domain=selected_domain, difficulty=selected_difficulty, topic_hint=topic_hint
            )
            options = question_data["options"]
            markdown = (
                f"**Generated practice question, not an official AWS exam question.**\n\n"
                f"{question_data['question']}\n\n"
                f"A. {options['A']}\n\nB. {options['B']}\n\nC. {options['C']}\n\nD. {options['D']}"
            )
            return markdown, question_data, "Question ready. Submit an answer to see the explanation."

        def submit_quiz(answer: str):
            result = app_service.submit_quiz_answer(answer)
            if "error" in result:
                return result["error"], app_service.progress_dashboard()
            verdict = "Correct" if result["is_correct"] else "Incorrect"
            markdown = (
                f"**{verdict}.** Correct answer: {result['correct_option']}.\n\n"
                f"{result['explanation']}"
            )
            return markdown, app_service.progress_dashboard()

        def save_feedback(rating_value: str, comment_value: str, message_id):
            result = app_service.record_feedback(rating_value, comment_value, message_id)
            return result["status"]

        suggested.change(choose_suggestion, inputs=suggested, outputs=question)
        send.click(
            ask,
            inputs=[question, chatbot, mode, domain, difficulty, explanation],
            outputs=[chatbot, question, sources, status, last_message_id],
        )
        question.submit(
            ask,
            inputs=[question, chatbot, mode, domain, difficulty, explanation],
            outputs=[chatbot, question, sources, status, last_message_id],
        )
        clear.click(clear_chat, outputs=[chatbot, status, sources, last_message_id])
        cancel.click(lambda: "Cancellation requested if supported by the active provider.", outputs=status)
        quiz_button.click(
            make_quiz,
            inputs=[domain, difficulty, quiz_topic],
            outputs=[quiz_question, current_question, quiz_result],
        )
        quiz_submit.click(submit_quiz, inputs=quiz_answer, outputs=[quiz_result, progress])
        refresh_progress.click(app_service.progress_dashboard, outputs=progress)
        feedback_button.click(save_feedback, inputs=[rating, comment, last_message_id], outputs=status)

    demo.is_gradio = True
    return demo


def sources_to_markdown(sources: list[dict[str, object]]) -> str:
    if not sources:
        return "No sources retrieved."
    return "\n".join(f"- [{item['title']}]({item['url']})" for item in sources)


def json_pretty(value: object) -> str:
    return json.dumps(value, indent=2)
