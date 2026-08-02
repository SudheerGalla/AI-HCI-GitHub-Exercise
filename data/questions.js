export const questions = [
  {
    id: "aui-01",
    topic: "adaptive_ui",
    level: 1,
    difficulty: "beginner",
    prompt: "Which statement best defines an adaptive user interface?",
    options: [
      "A fixed interface that uses responsive CSS only",
      "An interface that changes at runtime using information about the user or context",
      "An interface that a designer revises after usability testing",
      "A screen whose colors can be changed only by an administrator",
    ],
    answer: 1,
    hint: "Focus on who initiates the change and when it occurs.",
    explanation: {
      concise: "Adaptive UIs change at runtime using a user or context model.",
      standard:
        "An adaptive UI automatically changes content, presentation, navigation, or behavior during use based on evidence about the user, task, device, or environment.",
      guidance:
        "Responsive layout reacts mainly to viewport properties, while adaptivity can use interaction history, skill, preferences, and context.",
    },
  },
  {
    id: "aui-02",
    topic: "adaptive_ui",
    level: 1,
    difficulty: "beginner",
    prompt: "What is the clearest difference between an adaptive and an adaptable interface?",
    options: [
      "Adaptive interfaces are always mobile apps",
      "Adaptable interfaces use AI, while adaptive interfaces never do",
      "The system drives adaptive changes; the user directly configures adaptable changes",
      "There is no meaningful difference",
    ],
    answer: 2,
    hint: "Consider system initiative versus user initiative.",
    explanation: {
      concise: "Adaptive is system-driven; adaptable is user-configured.",
      standard:
        "Adaptivity means the system initiates a change from observed evidence, whereas adaptability gives the user explicit controls to configure the interface.",
      guidance:
        "Good systems often combine both: useful automatic recommendations plus visible controls that let the user accept, reject, or override them.",
    },
  },
  {
    id: "aui-03",
    topic: "adaptive_ui",
    level: 2,
    difficulty: "intermediate",
    prompt: "Which group contains only useful runtime signals for a learning interface?",
    options: [
      "Correctness, response time, confidence, and selected accessibility preferences",
      "Developer salary, source-file size, and company logo",
      "Only the learner's legal name",
      "Random values that change on each screen",
    ],
    answer: 0,
    hint: "Choose signals that are relevant to learning or interaction needs.",
    explanation: {
      concise: "Performance, pace, confidence, and preferences are relevant adaptation signals.",
      standard:
        "Correctness, response time, confidence, and accessibility preferences can support a relevant user model when they are collected minimally and interpreted cautiously.",
      guidance:
        "A signal should have a defensible relationship to the adaptation. Irrelevant personal data adds privacy risk without improving the decision.",
    },
  },
  {
    id: "aui-04",
    topic: "adaptive_ui",
    level: 3,
    difficulty: "advanced",
    prompt: "Why should an adaptive interface usually change progressively rather than rearrange itself after every action?",
    options: [
      "Progressive change reduces disorientation and preserves learned interaction patterns",
      "Progressive change guarantees perfect predictions",
      "Users never notice gradual changes",
      "Frequent rearrangement is prohibited by HTML",
    ],
    answer: 0,
    hint: "Think about spatial memory, predictability, and user trust.",
    explanation: {
      concise: "Progressive adaptation protects predictability and spatial memory.",
      standard:
        "Abrupt, frequent rearrangement can disrupt spatial memory and make the interface feel unstable. Progressive adaptation allows the system to gather stronger evidence and lets users understand what changed.",
      guidance:
        "A practical policy uses thresholds, limits the number of simultaneous changes, announces material changes, and preserves an undo or override path.",
    },
  },
  {
    id: "iui-01",
    topic: "intelligent_ui",
    level: 1,
    difficulty: "beginner",
    prompt: "What makes an interface an Intelligent User Interface (IUI)?",
    options: [
      "It uses animation on every screen",
      "It represents and reasons about users, tasks, domains, or context to improve interaction",
      "It contains more than one menu",
      "It runs only on a powerful computer",
    ],
    answer: 1,
    hint: "Intelligence involves representation, reasoning, or learning—not decoration.",
    explanation: {
      concise: "An IUI uses models and reasoning to improve human-machine interaction.",
      standard:
        "An Intelligent User Interface applies AI-related capabilities such as user modeling, inference, recommendation, natural-language processing, or planning to make interaction more effective, efficient, or natural.",
      guidance:
        "The visible interface may look ordinary; the distinguishing feature is the computational reasoning that supports input, output, assistance, or interaction management.",
    },
  },
  {
    id: "iui-02",
    topic: "intelligent_ui",
    level: 2,
    difficulty: "intermediate",
    prompt: "Which statement best describes the relationship between IUIs and adaptive UIs?",
    options: [
      "They are identical terms in every situation",
      "Adaptive UIs are always intelligent, and all IUIs must rearrange layouts",
      "They overlap: an IUI may adapt, while an IUI can also assist without changing the UI",
      "They cannot be used in the same system",
    ],
    answer: 2,
    hint: "One concept describes intelligence broadly; the other focuses on runtime change.",
    explanation: {
      concise: "The concepts overlap, but neither completely contains the other.",
      standard:
        "An adaptive UI focuses on runtime changes to content, presentation, navigation, or behavior. An IUI is broader and can provide intelligent assistance, interpretation, or automation even when the visible UI stays stable.",
      guidance:
        "This study coach is both: its user model and recommendation policy are intelligent-interface components, and their decisions alter the interface at runtime.",
    },
  },
  {
    id: "iui-03",
    topic: "intelligent_ui",
    level: 2,
    difficulty: "intermediate",
    prompt: "What does mixed initiative mean in a human-AI interface?",
    options: [
      "The AI controls every action without interruption",
      "The human and system can each contribute initiative while preserving coordination and control",
      "Two users share one password",
      "The interface alternates colors automatically",
    ],
    answer: 1,
    hint: "The phrase concerns how control and initiative are shared.",
    explanation: {
      concise: "Mixed initiative coordinates contributions from both the person and the system.",
      standard:
        "Mixed-initiative interaction combines direct user action with system assistance or automation. The system may recommend or act, but users need appropriate control, feedback, and recovery options.",
      guidance:
        "In this project, the system recommends difficulty automatically while the learner can override that recommendation at any time.",
    },
  },
  {
    id: "iui-04",
    topic: "intelligent_ui",
    level: 3,
    difficulty: "advanced",
    prompt: "Which feature is intelligent but not necessarily adaptive?",
    options: [
      "A speech recognizer that interprets every user's commands while keeping the same layout",
      "A quiz that increases difficulty after strong performance",
      "A dashboard that enlarges text after the user selects large type",
      "A menu that changes order based on repeated selections",
    ],
    answer: 0,
    hint: "Look for AI-based interpretation without runtime personalization.",
    explanation: {
      concise: "Intelligent input interpretation can occur without interface adaptation.",
      standard:
        "Speech recognition uses AI-related interpretation and can make an interface intelligent even when the presentation and interaction policy do not personalize themselves over time.",
      guidance:
        "This demonstrates why IUI and adaptive UI are related but not synonymous: intelligence can support input, output, or task automation without adaptation.",
    },
  },
  {
    id: "hai-01",
    topic: "human_ai",
    level: 1,
    difficulty: "beginner",
    prompt: "What should an AI-enabled interface communicate before a user relies on it?",
    options: [
      "Only the product name",
      "What the system can do and how well it is likely to do it",
      "Its entire source code on the first screen",
      "A guarantee that it will never make a mistake",
    ],
    answer: 1,
    hint: "Good expectations begin with capability and limitation information.",
    explanation: {
      concise: "Set accurate expectations about capabilities and limitations.",
      standard:
        "Human-AI UX improves when the interface states what the system can do, signals uncertainty or limitations, and avoids encouraging inappropriate reliance.",
      guidance:
        "This coach labels its mastery estimate as an estimate and explains that the model is educational rather than diagnostic.",
    },
  },
  {
    id: "hai-02",
    topic: "human_ai",
    level: 2,
    difficulty: "intermediate",
    prompt: "Which response best supports user trust after an uncertain AI recommendation?",
    options: [
      "Hide the reason to keep the screen simple",
      "Present the recommendation as a command",
      "Show the evidence, express uncertainty, and provide an override",
      "Repeat the same recommendation until accepted",
    ],
    answer: 2,
    hint: "Trustworthy interaction combines explanation, calibration, and control.",
    explanation: {
      concise: "Explain the evidence, calibrate certainty, and preserve user control.",
      standard:
        "A trustworthy AI interface helps users understand why a recommendation appeared, communicates uncertainty proportionately, and provides a practical way to correct or override it.",
      guidance:
        "The adaptation log in this project exposes the evidence behind changes, while settings permit immediate reversal.",
    },
  },
  {
    id: "hai-03",
    topic: "human_ai",
    level: 2,
    difficulty: "intermediate",
    prompt: "How can AI improve user experience without replacing user judgment?",
    options: [
      "By ranking relevant options and reducing routine effort while leaving consequential choices to the user",
      "By hiding all manual controls",
      "By making every task fully automatic",
      "By collecting as much data as possible regardless of relevance",
    ],
    answer: 0,
    hint: "Look for augmentation rather than unconditional automation.",
    explanation: {
      concise: "AI can reduce routine effort while users retain consequential decisions.",
      standard:
        "AI can improve UX through relevant recommendations, proactive help, language assistance, error prevention, and personalization. These benefits are strongest when automation is proportionate to risk and users retain meaningful control.",
      guidance:
        "A mixed-initiative design treats AI as support: it narrows choices and suggests actions but does not silently remove the user's agency.",
    },
  },
  {
    id: "hai-04",
    topic: "human_ai",
    level: 3,
    difficulty: "advanced",
    prompt: "Which evaluation plan best tests whether adaptation improves UX?",
    options: [
      "Measure only whether the code runs",
      "Compare task success, time, errors, perceived control, and satisfaction across adaptive and non-adaptive conditions",
      "Ask the developer whether the interface looks intelligent",
      "Count how many adaptation rules exist",
    ],
    answer: 1,
    hint: "UX evaluation needs behavioral and subjective outcomes plus a comparison.",
    explanation: {
      concise: "Evaluate outcomes and perceptions against a suitable baseline.",
      standard:
        "A strong evaluation combines objective measures such as success, time, and error rate with subjective measures such as control, workload, trust, and satisfaction, ideally against a stable baseline.",
      guidance:
        "Adaptation accuracy alone is insufficient: a technically correct change can still surprise, distract, stereotype, or burden the user.",
    },
  },
  {
    id: "rai-01",
    topic: "responsible_ai",
    level: 1,
    difficulty: "beginner",
    prompt: "Why does this project store its learner profile only in the browser?",
    options: [
      "Local storage guarantees that code has no bugs",
      "It minimizes data exposure while still supporting personalization",
      "It makes informed consent unnecessary",
      "It prevents users from resetting their data",
    ],
    answer: 1,
    hint: "The choice concerns data minimization and privacy.",
    explanation: {
      concise: "Local storage reduces unnecessary exposure of interaction data.",
      standard:
        "Keeping the profile in the browser supports data minimization because the demonstration does not require a remote account or analytics service to personalize the experience.",
      guidance:
        "Local storage is not absolute security, but it reduces collection scope and makes a visible reset control practical.",
    },
  },
  {
    id: "rai-02",
    topic: "responsible_ai",
    level: 2,
    difficulty: "intermediate",
    prompt: "What is a common cold-start risk in adaptive systems?",
    options: [
      "The system has little evidence and may make premature assumptions about a new user",
      "The browser is physically cold",
      "The interface can never collect interaction evidence",
      "Every new user has identical needs",
    ],
    answer: 0,
    hint: "Think about how much evidence exists at the beginning.",
    explanation: {
      concise: "Cold start means adaptation begins with insufficient user evidence.",
      standard:
        "At cold start, an adaptive system has limited behavioral evidence and can make unstable or stereotyped predictions. Conservative defaults and explicit preferences reduce this risk.",
      guidance:
        "This coach begins in a guided, comfortable mode and waits for multiple attempts before increasing difficulty or compressing the layout.",
    },
  },
  {
    id: "rai-03",
    topic: "responsible_ai",
    level: 2,
    difficulty: "intermediate",
    prompt: "Which design best protects autonomy in an adaptive UI?",
    options: [
      "Silent adaptation with no explanation",
      "Permanent changes that cannot be reversed",
      "Visible reasons, manual overrides, and a reset option",
      "Using a more complex model than necessary",
    ],
    answer: 2,
    hint: "Autonomy depends on understanding and controlling changes.",
    explanation: {
      concise: "Reasons, overrides, and reset controls preserve autonomy.",
      standard:
        "Users should be able to understand material adaptations, correct mistaken assumptions, choose stable preferences, and reset accumulated profile data.",
      guidance:
        "These controls convert adaptation from an opaque system decision into a negotiated, mixed-initiative interaction.",
    },
  },
  {
    id: "rai-04",
    topic: "responsible_ai",
    level: 3,
    difficulty: "advanced",
    prompt: "What is the most defensible response when an adaptive model is uncertain?",
    options: [
      "Make a large irreversible change",
      "Use a conservative default, disclose the uncertainty, and gather more relevant evidence",
      "Collect unrelated personal data",
      "Pretend the estimate is certain",
    ],
    answer: 1,
    hint: "Uncertainty should reduce the strength of automatic action.",
    explanation: {
      concise: "Use a conservative, transparent, and reversible response.",
      standard:
        "When evidence is weak, the system should limit the cost of error by choosing a conservative default, communicating uncertainty, and gathering more task-relevant evidence before a stronger adaptation.",
      guidance:
        "This principle aligns the degree of automation with confidence and the consequence of a wrong prediction.",
    },
  },
];
