# Adaptive Study Coach

Adaptive Study Coach is a dependency-free web application that demonstrates an
AI-based adaptive user interface. It learns from answer correctness, response
time, confidence, and explicit preferences, then changes question difficulty,
explanation depth, hint support, layout density, and presentation settings at
runtime.

The project is deliberately explainable and privacy-preserving. The user model
runs entirely in the browser, the adaptation log states why decisions were
made, and every automatic choice can be overridden or reset.

## Run the project

Requirements: Node.js 18 or newer.

```bash
npm start
```

Open <http://127.0.0.1:8080> and answer several questions. The interface will
adapt as the local evidence changes. Press `Ctrl+C` to stop the server.

No installation or internet connection is required. You may also serve the
folder with another static web server, such as `python3 -m http.server 8080`.

## Run the tests

```bash
npm test
```

The tests validate mastery updates, preference overrides, evidence logging,
weak-topic recommendations, and difficulty progression.

## What adapts

| Evidence or choice | Runtime response |
| --- | --- |
| Correctness, response time, confidence | Updates the topic mastery estimate |
| Sustained mastery | Progresses from beginner to intermediate or advanced questions |
| Incorrect answer or limited evidence | Uses guided explanations and makes hints readily available |
| Strong mastery and a correct streak | Uses more concise explanations and on-request hints |
| Strong mastery and faster response pace | Uses a more compact content layout |
| Manual difficulty or explanation setting | Overrides the automatic recommendation |
| Text size, contrast, and motion controls | Immediately applies the learner's accessibility preference |

## Explainability, control, and privacy

- The “Why the interface changed” log describes the evidence and resulting
  decision in plain language.
- The profile labels mastery as an estimate and does not claim diagnostic or
  psychometric validity.
- Automatic difficulty and explanation choices can be overridden.
- Reset deletes the complete profile from browser `localStorage`.
- No account, analytics script, API key, cookie, or remote request is used.

## Project structure

```text
adaptive-study-coach/
├── data/questions.js
├── docs/ARCHITECTURE.md
├── index.html
├── src/adaptiveEngine.js
├── src/app.js
├── styles.css
├── tests/adaptiveEngine.test.js
├── serve.mjs
└── package.json
```

## Publish to GitHub

Create an empty repository named `adaptive-study-coach`, then run these commands
from this project directory. Replace `YOUR-USERNAME` with your GitHub username.

```bash
git init
git add .
git commit -m "Create explainable adaptive study interface"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/adaptive-study-coach.git
git push -u origin main
```

Repository URL to place in the report:
`https://github.com/YOUR-USERNAME/adaptive-study-coach`

## Source and research citations

The source code is authored for the AI-Based Adaptive Human-Computer
Interaction assignment and is released under the MIT License. The design is
informed by the research listed in `docs/ARCHITECTURE.md`; DOI links are also
included in the decision engine comments. The mastery update is a transparent,
project-specific online heuristic and should not be represented as a validated
educational measurement model.

## AI-use disclosure

OpenAI ChatGPT in Codex work mode assisted with planning, code drafting,
debugging, unit-test creation, documentation, and report formatting. The author
is responsible for reviewing the logic, running the tests, verifying the
interface, replacing submission placeholders, and deciding what to submit.
