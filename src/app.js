import { questions } from "../data/questions.js";
import {
  TOPICS,
  createDefaultProfile,
  explanationFor,
  inferSettings,
  normalizeProfile,
  overallMastery,
  recommendationReason,
  recordAttempt,
  selectNextQuestion,
  updatePreference,
} from "./adaptiveEngine.js";

const STORAGE_KEY = "adaptive-study-coach-profile-v1";

const elements = {
  modeSummary: document.querySelector("#mode-summary"),
  modeReason: document.querySelector("#mode-reason"),
  overallScore: document.querySelector("#overall-score"),
  scoreRing: document.querySelector(".score-ring"),
  masteryList: document.querySelector("#mastery-list"),
  accuracy: document.querySelector("#accuracy-value"),
  streak: document.querySelector("#streak-value"),
  attempts: document.querySelector("#attempt-value"),
  difficultySelect: document.querySelector("#difficulty-select"),
  explanationSelect: document.querySelector("#explanation-select"),
  textScaleSelect: document.querySelector("#text-scale-select"),
  contrastToggle: document.querySelector("#contrast-toggle"),
  motionToggle: document.querySelector("#motion-toggle"),
  resetButton: document.querySelector("#reset-button"),
  resetDialog: document.querySelector("#reset-dialog"),
  confirmReset: document.querySelector("#confirm-reset"),
  topicPill: document.querySelector("#topic-pill"),
  difficultyPill: document.querySelector("#difficulty-pill"),
  supportPill: document.querySelector("#support-pill"),
  questionCount: document.querySelector("#question-count"),
  questionHeading: document.querySelector("#question-heading"),
  selectionReason: document.querySelector("#selection-reason"),
  answerForm: document.querySelector("#answer-form"),
  answerOptions: document.querySelector("#answer-options"),
  confidenceInput: document.querySelector("#confidence-input"),
  confidenceLabel: document.querySelector("#confidence-label"),
  hintButton: document.querySelector("#hint-button"),
  submitButton: document.querySelector("#submit-button"),
  hintPanel: document.querySelector("#hint-panel"),
  hintText: document.querySelector("#hint-text"),
  feedbackPanel: document.querySelector("#feedback-panel"),
  feedbackHeading: document.querySelector("#feedback-heading"),
  feedbackIcon: document.querySelector("#feedback-icon"),
  feedbackExplanation: document.querySelector("#feedback-explanation"),
  masteryChange: document.querySelector("#mastery-change"),
  nextButton: document.querySelector("#next-button"),
  logToggle: document.querySelector("#log-toggle"),
  adaptationLog: document.querySelector("#adaptation-log"),
  liveRegion: document.querySelector("#live-region"),
};

let profile = loadProfile();
let currentQuestion = selectNextQuestion(questions, profile);
let questionStartedAt = Date.now();
let answered = false;

function loadProfile() {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    return stored ? normalizeProfile(JSON.parse(stored)) : createDefaultProfile();
  } catch {
    return createDefaultProfile();
  }
}

function saveProfile() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(profile));
}

function titleCase(value) {
  return value
    .split("-")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function renderProfile() {
  const settings = inferSettings(profile);
  const mastery = overallMastery(profile);
  const masteryPercent = Math.round(mastery * 100);
  elements.overallScore.textContent = `${masteryPercent}%`;
  elements.scoreRing.style.setProperty("--score-angle", `${masteryPercent}%`);
  elements.accuracy.textContent = profile.attempts
    ? `${Math.round((profile.correct / profile.attempts) * 100)}%`
    : "—";
  elements.streak.textContent = String(profile.streak);
  elements.attempts.textContent = String(profile.attempts);

  elements.modeSummary.textContent = `${titleCase(settings.explanation)} · ${titleCase(
    settings.difficulty,
  )}`;
  elements.modeReason.textContent =
    profile.preferences.difficulty === "auto" && profile.preferences.explanation === "auto"
      ? `${masteryPercent}% mastery · ${profile.attempts} evidence point${
          profile.attempts === 1 ? "" : "s"
        }`
      : "Includes your manual preference";

  elements.masteryList.replaceChildren(
    ...Object.entries(profile.mastery).map(([topic, value]) => {
      const container = document.createElement("div");
      container.className = "mastery-item";
      const percent = Math.round(value * 100);
      container.innerHTML = `
        <div class="mastery-item-header">
          <strong>${TOPICS[topic]}</strong><span>${percent}%</span>
        </div>
        <div class="mastery-track" role="progressbar" aria-label="${TOPICS[topic]} mastery" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${percent}">
          <div class="mastery-fill" style="width: ${percent}%"></div>
        </div>`;
      return container;
    }),
  );

  elements.difficultySelect.value = profile.preferences.difficulty;
  elements.explanationSelect.value = profile.preferences.explanation;
  elements.textScaleSelect.value = profile.preferences.textScale;
  elements.contrastToggle.checked = profile.preferences.contrast === "high";
  elements.motionToggle.checked = profile.preferences.motion === "reduced";

  document.body.classList.toggle("text-large", settings.textScale === "large");
  document.body.classList.toggle("text-extra-large", settings.textScale === "extra-large");
  document.body.classList.toggle("high-contrast", settings.contrast === "high");
  document.body.classList.toggle("reduce-motion", settings.motion === "reduced");
  document.body.classList.toggle("density-compact", settings.density === "compact");

  renderAdaptationLog();
}

function renderAdaptationLog() {
  const visibleItems = profile.adaptationLog.slice(0, 5);
  elements.adaptationLog.replaceChildren(
    ...visibleItems.map((entry) => {
      const item = document.createElement("li");
      const time = new Date(entry.timestamp);
      item.innerHTML = `<span>${entry.message}</span><time datetime="${entry.timestamp}">${time.toLocaleTimeString(
        [],
        { hour: "numeric", minute: "2-digit" },
      )}</time>`;
      return item;
    }),
  );
}

function renderQuestion() {
  answered = false;
  questionStartedAt = Date.now();
  const settings = inferSettings(profile);
  const questionNumber = profile.attempts + 1;

  elements.topicPill.textContent = TOPICS[currentQuestion.topic];
  elements.difficultyPill.textContent = titleCase(currentQuestion.difficulty);
  elements.supportPill.textContent = `${titleCase(settings.explanation)} support`;
  elements.questionCount.textContent = `Question ${questionNumber}`;
  elements.questionHeading.textContent = currentQuestion.prompt;
  elements.selectionReason.textContent = recommendationReason(currentQuestion, profile);
  elements.hintText.textContent = currentQuestion.hint;
  elements.hintPanel.hidden = true;
  elements.feedbackPanel.hidden = true;
  elements.feedbackPanel.className = "feedback-panel";
  elements.confidenceInput.value = "50";
  elements.confidenceLabel.textContent = "50%";
  elements.submitButton.disabled = false;
  elements.hintButton.disabled = false;

  elements.answerOptions.replaceChildren(
    ...currentQuestion.options.map((option, index) => {
      const label = document.createElement("label");
      label.className = "answer-option";
      label.dataset.optionIndex = String(index);
      label.innerHTML = `
        <input type="radio" name="answer" value="${index}" required />
        <span>${option}</span>`;
      return label;
    }),
  );
}

function showFeedback(selectedIndex) {
  const settingsBefore = inferSettings(profile);
  const previousTopicMastery = profile.mastery[currentQuestion.topic];
  const isCorrect = selectedIndex === currentQuestion.answer;
  const responseMs = Math.max(1_000, Date.now() - questionStartedAt);

  profile = recordAttempt(profile, {
    questionId: currentQuestion.id,
    topic: currentQuestion.topic,
    isCorrect,
    responseMs,
    confidence: Number(elements.confidenceInput.value),
  });
  saveProfile();

  const settingsAfter = inferSettings(profile);
  const newTopicMastery = profile.mastery[currentQuestion.topic];
  const delta = Math.round((newTopicMastery - previousTopicMastery) * 100);

  elements.answerOptions.querySelectorAll(".answer-option").forEach((label) => {
    const index = Number(label.dataset.optionIndex);
    const input = label.querySelector("input");
    input.disabled = true;
    if (index === currentQuestion.answer) label.classList.add("correct");
    if (index === selectedIndex && !isCorrect) label.classList.add("incorrect");
  });

  elements.feedbackPanel.hidden = false;
  elements.feedbackPanel.classList.add(isCorrect ? "is-correct" : "is-incorrect");
  elements.feedbackHeading.textContent = isCorrect
    ? "Correct—your model learned from that."
    : "Not quite—support has been adjusted.";
  elements.feedbackIcon.textContent = isCorrect ? "✓" : "↺";
  elements.feedbackExplanation.textContent = explanationFor(
    currentQuestion,
    settingsAfter.explanation,
  );
  elements.masteryChange.textContent = `${TOPICS[currentQuestion.topic]} mastery ${
    delta >= 0 ? "+" : ""
  }${delta} points · ${Math.round(responseMs / 1000)}s response`;
  elements.submitButton.disabled = true;
  elements.hintButton.disabled = true;

  const modeChanged =
    settingsBefore.difficulty !== settingsAfter.difficulty ||
    settingsBefore.explanation !== settingsAfter.explanation;
  elements.liveRegion.textContent = `${isCorrect ? "Correct" : "Incorrect"}. ${
    modeChanged ? "The adaptive mode changed." : "The learner model was updated."
  }`;
  answered = true;
  renderProfile();
  elements.feedbackPanel.focus({ preventScroll: true });
}

elements.answerForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (answered) return;
  const selected = new FormData(elements.answerForm).get("answer");
  if (selected === null) return;
  showFeedback(Number(selected));
});

elements.nextButton.addEventListener("click", () => {
  currentQuestion = selectNextQuestion(questions, profile, currentQuestion.id);
  renderQuestion();
  elements.questionHeading.focus({ preventScroll: true });
  document.querySelector("#question-card").scrollIntoView({ behavior: "smooth", block: "start" });
});

elements.hintButton.addEventListener("click", () => {
  elements.hintPanel.hidden = !elements.hintPanel.hidden;
  elements.hintButton.textContent = elements.hintPanel.hidden ? "Show hint" : "Hide hint";
});

elements.confidenceInput.addEventListener("input", () => {
  elements.confidenceLabel.textContent = `${elements.confidenceInput.value}%`;
});

function handlePreference(key, value) {
  profile = updatePreference(profile, key, value);
  saveProfile();
  renderProfile();
  if (!answered && (key === "difficulty" || key === "explanation")) {
    currentQuestion = selectNextQuestion(questions, profile, currentQuestion.id);
    renderQuestion();
  }
  elements.liveRegion.textContent = `${key} preference changed to ${value}.`;
}

elements.difficultySelect.addEventListener("change", (event) =>
  handlePreference("difficulty", event.target.value),
);
elements.explanationSelect.addEventListener("change", (event) =>
  handlePreference("explanation", event.target.value),
);
elements.textScaleSelect.addEventListener("change", (event) =>
  handlePreference("textScale", event.target.value),
);
elements.contrastToggle.addEventListener("change", (event) =>
  handlePreference("contrast", event.target.checked ? "high" : "standard"),
);
elements.motionToggle.addEventListener("change", (event) =>
  handlePreference("motion", event.target.checked ? "reduced" : "full"),
);

elements.logToggle.addEventListener("click", () => {
  const expanded = elements.logToggle.getAttribute("aria-expanded") === "true";
  elements.logToggle.setAttribute("aria-expanded", String(!expanded));
  elements.logToggle.textContent = expanded ? "Show details" : "Hide details";
  elements.adaptationLog.hidden = expanded;
});

elements.resetButton.addEventListener("click", () => {
  if (typeof elements.resetDialog.showModal === "function") {
    elements.resetDialog.showModal();
  } else if (window.confirm("Remove the local learning profile?")) {
    resetProfile();
  }
});

elements.resetDialog.addEventListener("close", () => {
  if (elements.resetDialog.returnValue === "confirm") resetProfile();
});

function resetProfile() {
  localStorage.removeItem(STORAGE_KEY);
  profile = createDefaultProfile();
  currentQuestion = selectNextQuestion(questions, profile);
  saveProfile();
  renderProfile();
  renderQuestion();
  elements.liveRegion.textContent = "The local learning profile was reset.";
}

renderProfile();
renderQuestion();
