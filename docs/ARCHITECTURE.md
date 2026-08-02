# Adaptive Study Coach Architecture

## Purpose

Adaptive Study Coach demonstrates AI-based adaptive human-computer interaction
without a remote service. It builds a small user model from task-relevant
evidence and uses an explainable recommendation policy to change the learning
interface during use.

## Runtime loop

1. **Observe:** Capture answer correctness, response time, confidence, and
   explicit accessibility preferences.
2. **Model:** Update a bounded mastery estimate for the question's topic.
3. **Infer:** Determine suitable difficulty, explanation depth, hint support,
   and layout density.
4. **Recommend:** Score candidate questions by weakest topic, difficulty fit,
   and recency.
5. **Adapt:** Apply the resulting presentation and learning-support settings.
6. **Explain and defer:** Add a plain-language reason to the adaptation log and
   let the learner override or reset the model.

## Components

| File | Responsibility |
| --- | --- |
| `index.html` | Semantic structure, form controls, live regions, and dialog |
| `styles.css` | Responsive layout, text scaling, contrast, density, and motion preferences |
| `data/questions.js` | Local question bank at three difficulty levels |
| `src/adaptiveEngine.js` | User model, online mastery update, inference, and recommendation policy |
| `src/app.js` | Browser state, DOM rendering, event handling, and `localStorage` persistence |
| `tests/adaptiveEngine.test.js` | Deterministic unit tests for the adaptive policy |
| `serve.mjs` | Dependency-free local static server |

## Adaptation rules

The mastery estimate begins conservatively at 0.42. Each attempt moves the
topic estimate toward an observation produced from correctness, speed, and
confidence. The learning rate is 0.28, limiting abrupt changes. Automatic
difficulty remains beginner until the model has at least two evidence points;
advanced difficulty requires at least five attempts and stronger mastery.

Manual difficulty and explanation settings override inferred settings. Text
size, contrast, and motion are always user-selected. All data is stored under
one browser `localStorage` key and can be deleted through Reset.

## Research foundations

- Amershi, S., et al. (2019). Guidelines for human-AI interaction.
  <https://doi.org/10.1145/3290605.3300233>
- Brusilovsky, P. (2001). Adaptive hypermedia.
  <https://doi.org/10.1023/A:1011143116306>
- Gajos, K. Z., Weld, D. S., & Wobbrock, J. O. (2010). Automatically
  generating personalized user interfaces with Supple.
  <https://doi.org/10.1016/j.artint.2010.05.005>
- Horvitz, E. (1999). Principles of mixed-initiative user interfaces.
  <https://doi.org/10.1145/302979.303030>
- Maybury, M. T., & Wahlster, W. (Eds.). (1998). *Readings in intelligent
  user interfaces*. Morgan Kaufmann.
