/**
 * Adaptive Study Coach decision engine.
 *
 * The engine uses an interpretable user model and utility-scored recommendation
 * policy. It is intentionally local and deterministic: no personal learning
 * data leaves the browser, and every UI change can be explained or overridden.
 *
 * Research foundations:
 * - Brusilovsky (2001), https://doi.org/10.1023/A:1011143116306
 * - Horvitz (1999), https://doi.org/10.1145/302979.303030
 * - Amershi et al. (2019), https://doi.org/10.1145/3290605.3300233
 */

export const TOPICS = {
  adaptive_ui: "Adaptive UIs",
  intelligent_ui: "Intelligent UIs",
  human_ai: "Human-AI UX",
  responsible_ai: "Responsible Adaptation",
};

export const DIFFICULTY_LEVELS = {
  beginner: 1,
  intermediate: 2,
  advanced: 3,
};

const DEFAULT_MASTERY = 0.42;
const MAX_LOG_ITEMS = 12;
const MAX_RECENT_QUESTIONS = 8;

export function clamp(value, minimum = 0, maximum = 1) {
  return Math.min(maximum, Math.max(minimum, value));
}

export function createDefaultProfile() {
  return {
    version: 1,
    attempts: 0,
    correct: 0,
    streak: 0,
    averageResponseMs: 0,
    lastAttempt: null,
    mastery: Object.fromEntries(
      Object.keys(TOPICS).map((topic) => [topic, DEFAULT_MASTERY]),
    ),
    recentQuestions: [],
    preferences: {
      difficulty: "auto",
      explanation: "auto",
      textScale: "normal",
      contrast: "standard",
      motion: "full",
    },
    adaptationLog: [
      {
        timestamp: new Date().toISOString(),
        message:
          "Started in guided mode while the local learner model gathers evidence.",
      },
    ],
  };
}

export function normalizeProfile(candidate) {
  const baseline = createDefaultProfile();
  if (!candidate || candidate.version !== baseline.version) return baseline;

  return {
    ...baseline,
    ...candidate,
    mastery: { ...baseline.mastery, ...(candidate.mastery || {}) },
    preferences: {
      ...baseline.preferences,
      ...(candidate.preferences || {}),
    },
    recentQuestions: Array.isArray(candidate.recentQuestions)
      ? candidate.recentQuestions.slice(0, MAX_RECENT_QUESTIONS)
      : [],
    adaptationLog: Array.isArray(candidate.adaptationLog)
      ? candidate.adaptationLog.slice(0, MAX_LOG_ITEMS)
      : baseline.adaptationLog,
  };
}

export function overallMastery(profile) {
  const values = Object.values(profile.mastery);
  return values.reduce((sum, value) => sum + value, 0) / values.length;
}

function speedEvidence(responseMs) {
  if (responseMs <= 12_000) return 1;
  if (responseMs <= 25_000) return 0.72;
  if (responseMs <= 45_000) return 0.45;
  return 0.25;
}

/**
 * Updates a probabilistic mastery estimate from correctness, response time, and
 * confidence. This is a transparent project-specific online learner, not a
 * claim of diagnostic or psychometric measurement.
 */
export function updateMastery(previous, { isCorrect, responseMs, confidence }) {
  const speed = speedEvidence(responseMs);
  const confidenceValue = clamp(Number(confidence) / 100);

  let observation;
  if (isCorrect) {
    observation = 0.68 + speed * 0.2 + confidenceValue * 0.08;
  } else {
    observation = 0.18 - confidenceValue * 0.08;
  }

  const learningRate = 0.28;
  return clamp(previous * (1 - learningRate) + observation * learningRate, 0.08, 0.96);
}

export function inferSettings(profile) {
  const mastery = overallMastery(profile);
  const lastWasIncorrect = profile.lastAttempt?.isCorrect === false;

  let inferredDifficulty = "beginner";
  if (mastery >= 0.72 && profile.attempts >= 5) {
    inferredDifficulty = "advanced";
  } else if (mastery >= 0.5 && profile.attempts >= 2) {
    inferredDifficulty = "intermediate";
  }

  let inferredExplanation = "standard";
  if (profile.attempts < 2 || lastWasIncorrect || mastery < 0.45) {
    inferredExplanation = "guided";
  } else if (mastery >= 0.76 && profile.streak >= 3) {
    inferredExplanation = "concise";
  }

  let hintMode = "after-delay";
  if (profile.attempts < 2 || lastWasIncorrect || mastery < 0.48) {
    hintMode = "available";
  } else if (mastery >= 0.74) {
    hintMode = "on-request";
  }

  const density =
    mastery >= 0.7 && profile.averageResponseMs > 0 && profile.averageResponseMs < 20_000
      ? "compact"
      : "comfortable";

  const difficulty =
    profile.preferences.difficulty === "auto"
      ? inferredDifficulty
      : profile.preferences.difficulty;
  const explanation =
    profile.preferences.explanation === "auto"
      ? inferredExplanation
      : profile.preferences.explanation;

  return {
    difficulty,
    inferredDifficulty,
    explanation,
    inferredExplanation,
    hintMode,
    density,
    textScale: profile.preferences.textScale,
    contrast: profile.preferences.contrast,
    motion: profile.preferences.motion,
    mastery,
  };
}

function describeChanges(before, after, profile) {
  const changes = [];
  const masteryPercent = Math.round(after.mastery * 100);

  if (before.difficulty !== after.difficulty) {
    const source =
      profile.preferences.difficulty === "auto" ? "mastery evidence" : "your override";
    changes.push(
      `Difficulty changed from ${before.difficulty} to ${after.difficulty} using ${source} (${masteryPercent}% overall mastery).`,
    );
  }
  if (before.explanation !== after.explanation) {
    const reason =
      profile.preferences.explanation === "auto"
        ? profile.lastAttempt?.isCorrect === false
          ? "the latest answer was incorrect"
          : "your recent performance changed"
        : "you selected a manual explanation preference";
    changes.push(
      `Explanation mode changed from ${before.explanation} to ${after.explanation} because ${reason}.`,
    );
  }
  if (before.hintMode !== after.hintMode) {
    changes.push(
      `Hint support changed from ${before.hintMode} to ${after.hintMode} based on recent accuracy and mastery.`,
    );
  }
  if (before.density !== after.density) {
    changes.push(
      `Layout density changed from ${before.density} to ${after.density} after considering mastery and response pace.`,
    );
  }

  return changes;
}

export function recordAttempt(profileInput, attempt) {
  const profile = normalizeProfile(profileInput);
  const before = inferSettings(profile);
  const topic = attempt.topic;
  const currentMastery = profile.mastery[topic] ?? DEFAULT_MASTERY;
  const newMastery = updateMastery(currentMastery, attempt);
  const nextAttempts = profile.attempts + 1;
  const nextAverageResponseMs =
    profile.attempts === 0
      ? attempt.responseMs
      : Math.round(
          (profile.averageResponseMs * profile.attempts + attempt.responseMs) /
            nextAttempts,
        );

  const updated = {
    ...profile,
    attempts: nextAttempts,
    correct: profile.correct + (attempt.isCorrect ? 1 : 0),
    streak: attempt.isCorrect ? profile.streak + 1 : 0,
    averageResponseMs: nextAverageResponseMs,
    lastAttempt: {
      questionId: attempt.questionId,
      topic,
      isCorrect: attempt.isCorrect,
      responseMs: attempt.responseMs,
      confidence: Number(attempt.confidence),
    },
    mastery: { ...profile.mastery, [topic]: newMastery },
    recentQuestions: [
      attempt.questionId,
      ...profile.recentQuestions.filter((id) => id !== attempt.questionId),
    ].slice(0, MAX_RECENT_QUESTIONS),
  };

  const after = inferSettings(updated);
  const changes = describeChanges(before, after, updated);
  const topicLabel = TOPICS[topic] || topic;
  const evidenceMessage = `${attempt.isCorrect ? "Correct" : "Incorrect"} answer in ${Math.round(
    attempt.responseMs / 1000,
  )}s updated ${topicLabel} mastery to ${Math.round(newMastery * 100)}%.`;
  const newLogItems = [evidenceMessage, ...changes].map((message) => ({
    timestamp: new Date().toISOString(),
    message,
  }));

  updated.adaptationLog = [...newLogItems, ...profile.adaptationLog].slice(
    0,
    MAX_LOG_ITEMS,
  );

  return updated;
}

export function updatePreference(profileInput, key, value) {
  const profile = normalizeProfile(profileInput);
  const before = inferSettings(profile);
  const updated = {
    ...profile,
    preferences: { ...profile.preferences, [key]: value },
  };
  const after = inferSettings(updated);
  const changes = describeChanges(before, after, updated);
  const message =
    changes[0] || `You changed ${key} to ${value}; the override takes effect immediately.`;

  updated.adaptationLog = [
    { timestamp: new Date().toISOString(), message },
    ...profile.adaptationLog,
  ].slice(0, MAX_LOG_ITEMS);
  return updated;
}

export function weakestTopic(profile) {
  return Object.entries(profile.mastery).sort((a, b) => a[1] - b[1])[0][0];
}

/**
 * Utility-scored recommendation policy. The score favors the weakest topic,
 * matches inferred difficulty, and penalizes recently seen questions.
 */
export function selectNextQuestion(questionBank, profileInput, currentId = null) {
  const profile = normalizeProfile(profileInput);
  const settings = inferSettings(profile);
  const targetTopic = weakestTopic(profile);
  const targetDifficulty = DIFFICULTY_LEVELS[settings.difficulty];

  const scored = questionBank
    .filter((question) => question.id !== currentId)
    .map((question) => {
      const topicBonus = question.topic === targetTopic ? 6 : 0;
      const difficultyFit = 4 - Math.abs(question.level - targetDifficulty) * 2;
      const recentIndex = profile.recentQuestions.indexOf(question.id);
      const recencyPenalty = recentIndex === -1 ? 0 : 8 - recentIndex * 0.7;
      return {
        question,
        score: topicBonus + difficultyFit - recencyPenalty,
      };
    })
    .sort((a, b) => b.score - a.score || a.question.id.localeCompare(b.question.id));

  return scored[0]?.question || questionBank[0];
}

export function explanationFor(question, mode) {
  if (mode === "concise") return question.explanation.concise;
  if (mode === "guided") {
    return `${question.explanation.standard} ${question.explanation.guidance}`;
  }
  return question.explanation.standard;
}

export function recommendationReason(question, profileInput) {
  const profile = normalizeProfile(profileInput);
  const topic = weakestTopic(profile);
  const settings = inferSettings(profile);
  if (question.topic === topic) {
    return `Selected ${TOPICS[topic]} because it is currently your lowest mastery area; ${settings.difficulty} difficulty matches the active learning policy.`;
  }
  return `Selected to match ${settings.difficulty} difficulty while avoiding recently answered questions.`;
}
