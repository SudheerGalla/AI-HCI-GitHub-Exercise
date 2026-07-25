from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from cloudmentor.app_core import CloudMentorApplication
from cloudmentor.config import CloudMentorConfig
from cloudmentor.models import CLF_C02_DOMAINS
from cloudmentor.security import escape_markdown_html

HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CloudMentor AI</title>
  <style>
    :root { color-scheme: light; font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
    body { margin: 0; background: #f7f8fb; color: #172033; }
    header { background: #14345c; color: white; padding: 18px 24px; }
    main { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(320px, 0.8fr); gap: 16px; padding: 16px; }
    section, aside { background: white; border: 1px solid #d9dee8; border-radius: 8px; padding: 16px; }
    label { display: block; font-weight: 650; margin-top: 10px; margin-bottom: 5px; }
    textarea, select, input { width: 100%; box-sizing: border-box; border: 1px solid #9ba8ba; border-radius: 6px; padding: 10px; font: inherit; }
    button { border: 0; border-radius: 6px; background: #1769aa; color: white; padding: 10px 14px; font-weight: 700; cursor: pointer; margin-top: 10px; }
    button.secondary { background: #5d6b7a; }
    button:focus, textarea:focus, select:focus, input:focus { outline: 3px solid #f9c74f; outline-offset: 2px; }
    #chat { min-height: 320px; max-height: 54vh; overflow: auto; border: 1px solid #d9dee8; padding: 12px; border-radius: 8px; background: #fbfcff; }
    .msg { margin: 0 0 14px; line-height: 1.45; }
    .user { font-weight: 700; color: #14345c; }
    .assistant { white-space: pre-wrap; }
    .notice { background: #fff7d6; border: 1px solid #e5c654; padding: 10px; border-radius: 6px; }
    pre { background: #f1f4f8; padding: 10px; border-radius: 6px; overflow: auto; }
    @media (max-width: 900px) { main { grid-template-columns: 1fr; } }
  </style>
</head>
<body>
  <header>
    <h1>CloudMentor AI</h1>
    <p>A local AWS Certified Cloud Practitioner CLF-C02 learning assistant.</p>
  </header>
  <main>
    <section>
      <p class="notice"><strong>Privacy:</strong> Do not enter AWS credentials, access keys, tokens, account numbers, or personal information.</p>
      <div id="chat" aria-live="polite"></div>
      <label for="question">Question</label>
      <textarea id="question" rows="4">What is the AWS shared responsibility model?</textarea>
      <label for="suggested">Suggested questions</label>
      <select id="suggested">
        <option>What is the AWS shared responsibility model?</option>
        <option>Which CLF-C02 domain covers AWS Budgets and Cost Explorer?</option>
        <option>Compare AWS Budgets and AWS Cost Explorer for a beginner.</option>
        <option>What does the Cloud Practitioner exam guide say about in-scope services?</option>
      </select>
      <div>
        <button id="send">Send</button>
        <button id="clear" class="secondary">Clear conversation</button>
      </div>
      <h2>Retrieved sources</h2>
      <pre id="sources">[]</pre>
    </section>
    <aside>
      <label for="mode">Learning mode</label>
      <select id="mode">
        <option>Ask AWS questions</option>
        <option>Explain concept</option>
        <option>Compare services</option>
        <option>Exam review</option>
      </select>
      <label for="domain">CLF-C02 domain</label>
      <select id="domain">__DOMAINS__</select>
      <label for="difficulty">Difficulty</label>
      <select id="difficulty">
        <option>Beginner</option>
        <option>Intermediate</option>
        <option>Exam review</option>
      </select>
      <label for="explanation">Explanation length</label>
      <select id="explanation">
        <option>Concise</option>
        <option>Detailed</option>
        <option>Step-by-step</option>
      </select>
      <h2>Practice quiz</h2>
      <label for="topic">Topic hint</label>
      <input id="topic" placeholder="shared responsibility">
      <button id="quiz">Generate practice question</button>
      <div id="quizQuestion"></div>
      <label for="answer">Answer</label>
      <select id="answer"><option>A</option><option>B</option><option>C</option><option>D</option></select>
      <button id="submitQuiz">Submit answer</button>
      <div id="quizResult"></div>
      <h2>Progress</h2>
      <button id="progressButton" class="secondary">Refresh progress</button>
      <pre id="progress">{}</pre>
      <h2>Feedback</h2>
      <label for="rating">Rating</label>
      <select id="rating"><option>Helpful</option><option>Not helpful</option></select>
      <label for="comment">Comment</label>
      <textarea id="comment" rows="2"></textarea>
      <button id="feedback">Save feedback</button>
      <p id="status">Ready.</p>
    </aside>
  </main>
<script>
const chat = document.getElementById("chat");
let lastMessageId = null;
function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
function renderAssistantMarkdown(text) {
  const escaped = escapeHtml(text || "");
  return escaped
    .replace(/\\[([^\\]]+)\\]\\((https?:\\/\\/[^\\s)]+)\\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>')
    .replaceAll("\\n", "<br>");
}
function addMessage(role, text) {
  const p = document.createElement("p");
  p.className = "msg " + role;
  if (role === "assistant") {
    p.innerHTML = "CloudMentor AI: " + renderAssistantMarkdown(text);
  } else {
    p.textContent = "You: " + text;
  }
  chat.appendChild(p);
  chat.scrollTop = chat.scrollHeight;
}
async function post(path, body) {
  const response = await fetch(path, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
  return await response.json();
}
document.getElementById("suggested").addEventListener("change", e => document.getElementById("question").value = e.target.value);
document.getElementById("send").addEventListener("click", async () => {
  const question = document.getElementById("question").value;
  addMessage("user", question);
  document.getElementById("status").textContent = "Processing...";
  const result = await post("/api/chat", {
    question,
    mode: document.getElementById("mode").value,
    domain: document.getElementById("domain").value,
    difficulty: document.getElementById("difficulty").value,
    explanation_length: document.getElementById("explanation").value
  });
  addMessage("assistant", result.answer || result.error);
  lastMessageId = result.message_id;
  document.getElementById("sources").textContent = JSON.stringify(result.retrieval_details || [], null, 2);
  document.getElementById("status").textContent = result.insufficient_evidence ? "Insufficient evidence." : "Ready.";
});
document.getElementById("clear").addEventListener("click", async () => {
  await post("/api/clear", {});
  chat.innerHTML = "";
  document.getElementById("sources").textContent = "[]";
  document.getElementById("status").textContent = "New conversation started.";
});
document.getElementById("quiz").addEventListener("click", async () => {
  const result = await post("/api/quiz/start", {
    domain: document.getElementById("domain").value,
    difficulty: document.getElementById("difficulty").value,
    topic_hint: document.getElementById("topic").value
  });
  const opts = result.options || {};
  document.getElementById("quizQuestion").innerText = `${result.notice}\\n\\n${result.question}\\n\\nA. ${opts.A}\\nB. ${opts.B}\\nC. ${opts.C}\\nD. ${opts.D}`;
  document.getElementById("quizResult").textContent = "";
});
document.getElementById("submitQuiz").addEventListener("click", async () => {
  const result = await post("/api/quiz/submit", {selected_option: document.getElementById("answer").value});
  document.getElementById("quizResult").textContent = result.error || `${result.is_correct ? "Correct" : "Incorrect"}. Correct answer: ${result.correct_option}. ${result.explanation}`;
  refreshProgress();
});
async function refreshProgress() {
  const result = await fetch("/api/progress");
  document.getElementById("progress").textContent = JSON.stringify(await result.json(), null, 2);
}
document.getElementById("progressButton").addEventListener("click", refreshProgress);
document.getElementById("feedback").addEventListener("click", async () => {
  const result = await post("/api/feedback", {rating: document.getElementById("rating").value, comment: document.getElementById("comment").value, message_id: lastMessageId});
  document.getElementById("status").textContent = result.status || result.error;
});
refreshProgress();
</script>
</body>
</html>
"""


def run_local_server(config: CloudMentorConfig | None = None, host: str = "127.0.0.1", port: int = 7860) -> None:
    config = config or CloudMentorConfig.from_env()
    app = CloudMentorApplication(config)
    html = HTML.replace(
        "__DOMAINS__", "".join(f"<option>{escape_markdown_html(domain)}</option>" for domain in CLF_C02_DOMAINS)
    )

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self._send(HTTPStatus.OK, html, content_type="text/html; charset=utf-8")
                return
            if parsed.path == "/api/progress":
                self._json(app.progress_dashboard())
                return
            if parsed.path == "/health":
                self._json({"status": "ok"})
                return
            self._json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            payload = self._read_json()
            try:
                if parsed.path == "/api/chat":
                    self._json(
                        app.ask(
                            payload.get("question", ""),
                            mode=payload.get("mode", "Ask AWS questions"),
                            domain=payload.get("domain", "All Domains"),
                            difficulty=payload.get("difficulty", "Beginner"),
                            explanation_length=payload.get("explanation_length", "Concise"),
                        )
                    )
                    return
                if parsed.path == "/api/quiz/start":
                    self._json(
                        app.create_quiz(
                            domain=payload.get("domain", "All Domains"),
                            difficulty=payload.get("difficulty", "Beginner"),
                            topic_hint=payload.get("topic_hint", ""),
                        )
                    )
                    return
                if parsed.path == "/api/quiz/submit":
                    self._json(app.submit_quiz_answer(payload.get("selected_option", "")))
                    return
                if parsed.path == "/api/feedback":
                    self._json(
                        app.record_feedback(
                            payload.get("rating", "Helpful"),
                            payload.get("comment", ""),
                            payload.get("message_id"),
                        )
                    )
                    return
                if parsed.path == "/api/clear":
                    self._json(app.clear_conversation())
                    return
                self._json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            except Exception as exc:
                self._json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)

        def log_message(self, format: str, *args: object) -> None:
            return

        def _read_json(self) -> dict[str, object]:
            length = int(self.headers.get("Content-Length", "0") or "0")
            if not length:
                parsed = parse_qs(urlparse(self.path).query)
                return {key: values[-1] for key, values in parsed.items()}
            raw = self.rfile.read(length)
            return json.loads(raw.decode("utf-8") or "{}")

        def _json(self, payload: dict[str, object], status: HTTPStatus = HTTPStatus.OK) -> None:
            self._send(status, json.dumps(payload), content_type="application/json")

        def _send(self, status: HTTPStatus, body: str, *, content_type: str) -> None:
            encoded = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

    server = ThreadingHTTPServer((host, port), Handler)
    print(f"CloudMentor AI local server running at http://{host}:{port}")
    server.serve_forever()
