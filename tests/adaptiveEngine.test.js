import test from "node:test";
import assert from "node:assert/strict";

import { questions } from "../data/questions.js";
import {
  createDefaultProfile,
  inferSettings,
  recordAttempt,
  selectNextQuestion,
  updateMastery,
  updatePreference,
  weakestTopic,
} from "../src/adaptiveEngine.js";

test("correct and fast evidence raises mastery", () => {
  const next = updateMastery(0.42, {
    isCorrect: true,
    responseMs: 8_000,
    confidence: 80,
  });
  assert.ok(next > 0.42);
});

test("incorrect and confident evidence lowers mastery", () => {
  const next = updateMastery(0.62, {
    isCorrect: false,
    responseMs: 10_000,
    confidence: 95,
  });
  assert.ok(next < 0.62);
});

test("recording an attempt updates totals and local evidence log", () => {
  const profile = createDefaultProfile();
  const updated = recordAttempt(profile, {
    questionId: "aui-01",
    topic: "adaptive_ui",
    isCorrect: true,
    responseMs: 11_000,
    confidence: 70,
  });
  assert.equal(updated.attempts, 1);
  assert.equal(updated.correct, 1);
  assert.equal(updated.streak, 1);
  assert.equal(updated.recentQuestions[0], "aui-01");
  assert.match(updated.adaptationLog[0].message, /updated Adaptive UIs mastery/);
});

test("manual preference overrides inferred difficulty", () => {
  const profile = updatePreference(createDefaultProfile(), "difficulty", "advanced");
  assert.equal(inferSettings(profile).difficulty, "advanced");
  assert.equal(inferSettings(profile).inferredDifficulty, "beginner");
});

test("question policy prioritizes the weakest topic", () => {
  const profile = createDefaultProfile();
  profile.mastery = {
    adaptive_ui: 0.78,
    intelligent_ui: 0.31,
    human_ai: 0.68,
    responsible_ai: 0.64,
  };
  profile.attempts = 3;
  assert.equal(weakestTopic(profile), "intelligent_ui");
  assert.equal(selectNextQuestion(questions, profile).topic, "intelligent_ui");
});

test("difficulty can advance after sustained strong evidence", () => {
  let profile = createDefaultProfile();
  for (let index = 0; index < 9; index += 1) {
    const topic = Object.keys(profile.mastery)[index % 4];
    profile = recordAttempt(profile, {
      questionId: `synthetic-${index}`,
      topic,
      isCorrect: true,
      responseMs: 7_000,
      confidence: 90,
    });
  }
  assert.notEqual(inferSettings(profile).difficulty, "beginner");
});
