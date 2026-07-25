from __future__ import annotations

import unittest

from cloudmentor.ui import app as ui_app
from cloudmentor.ui.app import _chat_message, _normalize_chat_history, _plain_chat_content


class UiChatFormatTests(unittest.TestCase):
    def test_normalizes_legacy_tuple_history_to_messages(self) -> None:
        history = [["What is IAM?", "AWS Identity and Access Management."]]

        self.assertEqual(
            _normalize_chat_history(history),
            [
                {"role": "user", "content": "What is IAM?"},
                {"role": "assistant", "content": "AWS Identity and Access Management."},
            ],
        )

    def test_preserves_messages_format(self) -> None:
        history = [{"role": "user", "content": "Compare EC2 and Lambda."}]

        self.assertEqual(
            _normalize_chat_history(history),
            [{"role": "user", "content": "Compare EC2 and Lambda."}],
        )

    def test_extracts_gradio_text_message_payloads(self) -> None:
        content = [{"text": "What is IAM?", "type": "text"}]

        self.assertEqual(_plain_chat_content(content), "What is IAM?")

    def test_chatbot_postprocess_accepts_normalized_history(self) -> None:
        if ui_app.gr is None:
            self.skipTest("Gradio is not installed")

        chatbot = ui_app.gr.Chatbot()
        chatbot.postprocess(
            [
                _chat_message("user", "What is S3?"),
                _chat_message("assistant", "Amazon S3 is object storage."),
            ]
        )


if __name__ == "__main__":
    unittest.main()
