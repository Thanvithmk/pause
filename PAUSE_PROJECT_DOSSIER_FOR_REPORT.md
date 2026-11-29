# PAUSE — Technical Dossier for the Major Project Report

**Status of this document:** evidence extraction from the workspace at `/Users/thanvithmk/Documents/MP_Lastest` on 29 November 2026.  
**What this document is:** source material for writing an academic report. It is not the report.  
**What was not done:** application code was not modified, tests were not re-executed, and model accuracy was not re-measured.

Another writer can use this file as the technical source for Chapters 4–8. Chapters 2 and 3 (literature) are not derivable from the code. Claims about papers must come from the papers themselves.

---

## 0. How to read evidence labels

| Label | Meaning |
| --- | --- |
| Verified | Directly supported by the current source file named in the citation. |
| Partially verified | The mechanism exists, but a broader claim (for example a live accuracy number) is not fully established by this extraction. |
| Unverified | Mentioned in an older document and not confirmed in the current source tree. |
| Stale documentation | A project document describes behaviour that the current source does not implement. |
| Proposed | A suggestion for the report. Not implemented. |
| Illustrative | A worked number computed from the implemented formulas. Not a measured model output. |

Citations use this form: `path` — `symbol` — what the code shows. Line numbers refer to the files as read during this extraction.

---

## 1. Naming

| Name | Where it appears | Evidence |
| --- | --- | --- |
| Pause / PAUSE | Product name in the README, the frontend package name `pause`, the local account username `pause`, and the UI tagline “Think Before You Send”. | Verified. `pptis-plus-plus/README.md`; `frontend/package.json`; `backend/modules/local_user.py`; `frontend/src/components/AppShell.jsx`. |
| PPTIS++ | Comment in `database/schema.sql` and in older audit documents. Historical internal name. | Verified as a comment, not as the UI name. |
| Personalized Predictive Toxicity Intervention System with Adaptive Behavioral Learning | Phrase used in the existing report-builder source as the Phase-II title of the work that produced PAUSE. | Partially verified. It is in `documentation/major_project_report/build/content_part3.py` (report draft). It is not a string in the application source. |
| PACL | Personalized Adaptive Contextual Liability. Implemented score. | Verified. `backend/modules/risk_calculation.py` module docstring and `calculate_pacl`. |
| CEL | Conversational Escalation Layer. Implemented feature `E = W · ΔX`. | Verified. Same file, `calculate_cel`. |
| RIL | Name of the feedback module `BehavioralLearning` in `backend/modules/ril.py`. It records intervention outcomes. It does not retrain a model on the request path. | Verified. See Section 8. |

Use **PAUSE** as the project name and **Pause** as the application name. If the college title line needs the long form, attribute it as the project title used in the existing report draft, not as a name printed by the software.

---

## 2. Project overview

### 2.1 Simple explanation

PAUSE is a chat window that looks at a message before it is delivered. The user types a message and presses Send. The system scores the wording, compares it with that user’s earlier sent messages, and either delivers it, warns the user, asks for a calmer rewrite, or holds it for a timed pause. A warning can still be sent if the user explicitly chooses “Send anyway”. A rewrite suggestion and a paused message cannot be delivered as the original text. After a pause, the user must change the wording and have it checked again.

The check uses a public toxicity model, a small slang-versus-literal classifier, a large lookup table of Gen Z phrases and emoji, and a remote rewriting service. It is one shared local profile. There is no login.

### 2.2 Technical explanation

PAUSE is a Flask JSON API plus a React single-page client, backed by PostgreSQL. A text draft is preprocessed, scanned for slang and emoji, optionally annotated, and scored by `unitary/toxic-bert` into six probabilities: toxic, threat, insult, severe toxic, obscene, and identity hate. Those six numbers are the message vector \(X_t\).

The toxic component \(T_b\) is adjusted against the user’s running average toxic score \(B_T\) to produce PACL. The change from the previous message in the same conversation produces an escalation feature \(E\). A logistic function of \(E\) and PACL produces an escalation probability \(P_{esc}\). Final risk is the average of PACL and \(P_{esc}\) with a fixed weight \(\alpha = 0.5\).

Risk is mapped to ALLOW, WARN, REWRITE, or DELAYED-SEND. After that mapping, rule layers may raise or lower the action without changing the numeric risk. REWRITE calls Groq model `openai/gpt-oss-120b` and keeps a suggestion only when a second toxicity pass calls it safer and below the WARN ceiling. DELAYED-SEND creates a 60-second lock. `POST /api/send` is a separate enforcement step: it refuses text that was edited after analysis, refuses REWRITE and DELAYED-SEND originals, and requires `send_anyway` for WARN.

The behaviour baseline updates only when a message is actually sent. Feedback stores a reward and an effectiveness ratio. Those statistics are shown on the dashboard. They do not change \(\lambda\), \(\alpha\), the thresholds, or the next decision.

### 2.3 Problem, motivation, users, and use case

| Item | Statement suitable for the report | Evidence |
| --- | --- | --- |
| Problem | A person can send a harsh, insulting, or threatening chat message in the moment, and a toxicity label by itself does not decide whether that draft may leave the device. | Interpretation of the implemented send gate. The problem statement is design intent, supported by the existence of the gate, not by a user study. |
| Motivation | Put a pause, a warning, or a rewrite between drafting and delivery, using the sender’s own recent level as context. | Verified as behaviour. Motivation wording is interpretation. |
| Intended user | A person composing their own chat messages. The running build has one local account named `pause`. | Verified. `local_user.py`. |
| Target use case | Pre-send moderation inside PAUSE’s own conversation screen. The same analysis and send endpoints can be called by another client. | Verified for the React client and the API. No second host application is in the workspace. |
| Core objective | Score a draft, choose one of four actions, and enforce that choice at send time. | Verified. `run_analysis_pipeline`, `DecisionEngine`, `send_analyzed_message`. |
| Secondary objectives visible in code | Explain the six scores and the risk terms in the UI; keep a per-user toxic average; record whether an intervention was cancelled, edited, or accepted; suggest a rewrite only when it scores safer; hold a high-risk draft for a countdown with short exercises; show a behaviour dashboard. | Verified in the modules named in later sections. |

### 2.4 What the project does

- Accepts typed text and rejects any `input_type` other than `text`.
- Creates and lists conversations for the single local user.
- Scores six toxicity dimensions with Toxic-BERT.
- Disambiguates dictionary slang with a frozen XLM-RoBERTa encoder and a trained linear head, threshold 0.58.
- Looks up Gen Z phrases and emoji and shows them. Emoji descriptions are appended to the text that Toxic-BERT sees. Gen Z definitions are not.
- Computes PACL, CEL, \(P_{esc}\), and final risk with the formulas in Section 7.
- Chooses and then possibly overrides an intervention.
- Enforces the intervention in a separate send endpoint.
- Updates the toxic baseline only after a successful send.
- Records intervention feedback and dashboard aggregates.
- Asks Groq, when the dashboard loads, for a topic label on stopped messages that do not yet have one.

### 2.5 What the project does not do

These items are absent from the current source tree. Older audits that describe them are stale.

- No user registration, login, logout, JWT, or password-reset flow. `modules/auth.py` is not in the tree. Vite still proxies `/auth`, and that proxy has no matching blueprint.
- No voice or speech-to-text path. `modules/speech_to_text.py` and `frontend/src/components/VoiceInput.jsx` are not in the tree. `POST /api/analyze` returns 400 if `input_type` is not `text`. The database enum still lists `voice`.
- No per-user authentication boundary. Ownership checks compare rows with the single local user id, so they do not separate two people.
- No model fine-tuning of Toxic-BERT or of XLM-RoBERTa at runtime.
- No request-path training of the escalation logistic. The training function exists and is not called by any route.
- No change to \(\lambda\), \(\alpha\), or the decision thresholds from feedback.
- No background worker. The delay timer is computed when status is read.
- No Docker files in the repository. `DEPLOYMENT.md` contains an example that it says is not committed.
- No Alembic migration history.
- No automated frontend test script in `package.json`. One small Node test file exists for message visibility.
- Settings does not edit thresholds, models, or the profile.

### 2.6 Main functions

1. Analyse a draft (`POST /api/analyze`).
2. Send only when the stored decision and the exact analysed text allow it (`POST /api/send`).
3. Warn, with an explicit override.
4. Rewrite through Groq, then re-score the suggestion.
5. Delay, with a lock, a countdown, and four calming exercises.
6. Record cancel / edit / accept.
7. Show risk terms, six scores, slang, emoji, and a behaviour dashboard.

### 2.7 Design decisions that are visible in code

- One local profile instead of accounts. `get_local_user` creates username `pause` if missing.
- PostgreSQL is mandatory outside tests. `create_app` raises if the URI is not `postgresql://` when not testing.
- Startup loads the slang encoder, the slang head, and Toxic-BERT, runs one inference each, and exits if either local model fails. A missing Groq key or a Groq model name other than `openai/gpt-oss-120b` also stops startup. There is no smaller fallback model.
- \(\lambda = 0.5\) and \(\alpha = 0.5\) are class attributes, not environment variables.
- Decision thresholds 0.30, 0.55, and 0.80 are class attributes, not environment variables.
- The escalation coefficients default to \(b = 0\), \(w_E = 1\), \(w_P = 1\) and may be overridden by environment variables or by `backend/escalation_logistic.json`. That JSON file is not in the workspace.
- Safety rules may change the action after the risk number is fixed. They do not replace \(X_t\) in the main pipeline.
- The original message is what the user sees and what send compares. Preprocessing does not replace the stored original text.
- A failed rewrite returns an error payload and does not invent a sentence or allow the original to send.

### 2.8 Distinctive aspects, stated without exaggeration

- The send decision is a separate, enforced step, not only a label on the screen.
- Personalisation is a running mean of the toxic score of sent messages, inserted into one linear adjustment. It is not a trained user model.
- Slang sense uses a frozen multilingual encoder with a linear head trained inside this project. Toxicity uses an off-the-shelf English multi-label model.
- Rewrite suggestions are accepted only after the same toxicity stack scores them as lower risk and in ALLOW or WARN.
- Context changes toxicity by an attribution rule (Section 6.4), not by fine-tuning.

### 2.9 Implementation status

The text-chat path from compose, through analysis, intervention, and enforced send, is implemented and wired from `Chat.jsx` to `run_analysis_pipeline`. Dashboard, history, and a static settings page are implemented. Voice, authentication, and runtime escalation training are not part of the current build. Several markdown files describe an older build; Section 21 lists them.

---

## 3. System architecture

### 3.1 Actual shape

The system is a two-process web application. The browser talks to Flask under `/api`. Flask orchestrates local Python modules and PostgreSQL. Two Hugging Face models run in-process. Groq is called only for rewrite and for dashboard topic labels.

```mermaid
flowchart LR
  UI["React client<br/>Vite :3000"] -->|"HTTP /api"| API["Flask app<br/>api/routes.py"]
  API --> PRE["Preprocessor"]
  API --> SLANG["SlangInterpreter<br/>xlm-roberta-base + linear head"]
  API --> LING["SlangRecognizer + EmojiRecognizer"]
  API --> TOX["ToxicityAnalyzer<br/>unitary/toxic-bert"]
  API --> SAFE["SafetyPatternAnalyzer<br/>regex, decision label only"]
  API --> CTX["contextual_threat.assess"]
  API --> RISK["RiskCalculator<br/>PACL, CEL, P_esc, R"]
  API --> DEC["DecisionEngine"]
  API --> REW["RewriteEngine<br/>Groq"]
  API --> DEL["DelayedSendManager"]
  API --> SEND["send_gateway"]
  API --> DB[("PostgreSQL")]
  RISK --> DB
  SEND --> PROF["BehaviorProfileManager"]
  PROF --> DB
  SEND --> RIL["BehavioralLearning"]
  RIL --> DB
  UI -->|"GET dashboard"| API
  API --> TOPIC["trigger_category<br/>Groq topic label"]
```

### 3.2 Component breakdown

| Component | Purpose | Inputs | Processing | Outputs | Status | Files |
| --- | --- | --- | --- | --- | --- | --- |
| React shell | Navigation and screens | User clicks and typing | Local state, Axios calls | Chat, dashboard, history, settings | Implemented | `frontend/src/App.jsx`, `AppShell.jsx`, `services/api.js` |
| Flask app | Process, CORS, logging, model check | HTTP | `create_app` | JSON errors and request logs | Implemented | `backend/app.py`, `backend/config.py` |
| Local account | Bind every request to one user | None | Get or create user `pause` | `g.current_user_id` | Implemented | `backend/modules/local_user.py` |
| Analysis pipeline | Order the modules | Text, optional conversation id | `run_analysis_pipeline` | Analysis JSON and DB rows | Implemented | `backend/api/routes.py` |
| Preprocessor | Clean placeholders, keep emoji | Raw text | URL, mention, hashtag replacement; tokenise | `cleaned_text`, tokens, emoji list | Implemented | `backend/modules/preprocessing.py` |
| Slang interpreter | Slang versus literal, then gloss known slang | Cleaned text | Frozen encoder, linear head, 36-term dictionary | Detections and enriched text | Implemented | `backend/modules/slang_layer.py` |
| Gen Z recognizer | Show saved phrase meanings | Cleaned text | Longest-match lookup in a 266,473-row CSV | Term list for the UI | Implemented; does not change risk | `backend/modules/slang_recognition.py` |
| Emoji recognizer | Describe emoji | Cleaned text | Grapheme scan plus 5,034-row CSV | Emoji notes; laughter flag | Implemented | `backend/modules/emoji_recognition.py`, `linguistic_features.py` |
| Toxicity analyser | Six scores | Enriched text and up to five prior messages | Toxic-BERT sigmoid; context attribution | Model vector | Implemented | `backend/modules/toxicity_model.py` |
| Safety patterns | Regex harm label | Unfolded text | Ordered detectors | `safety_label` and flags | Implemented; numeric overlay is not \(X_t\) | `backend/modules/safety_patterns.py` |
| Contextual threat | Decide whether a threat reading fits the object | Text | Token rules | `effect` clear or hold, and a floor | Implemented | `backend/modules/contextual_threat.py` |
| Risk calculator | PACL, CEL, \(P_{esc}\), \(R\), band | Vector, baseline, previous vector | Section 7 | Scores and mathematical decision | Implemented | `backend/modules/risk_calculation.py` |
| Decision engine | Final action | \(R\), vector, flags, safety label | Band, then five adjustments | Decision, confidence, UI payload | Implemented | `backend/modules/decision_engine.py` |
| Rewrite engine | Safer wording | Original text and up to five prior messages | Groq, then re-score | Suggestion or edit-only | Implemented | `backend/modules/rewrite_engine.py` |
| Delayed send | Hold a draft | Message id, risk | Insert lock for 60 seconds | Countdown and exercises | Implemented | `backend/modules/delayed_send.py` |
| Send gateway | Enforce the decision | Message id, exact text, action | Ownership, status, text match, lock, decision | Sent row or HTTP error | Implemented | `backend/modules/send_gateway.py` |
| Behaviour profile | Running means | Toxicity vector at send time | Incremental average | Six averages and a count | Implemented; only toxic average enters PACL | `backend/modules/behavior_profile.py` |
| Feedback (RIL) | Record outcomes | Response and outcome | Reward table and success ratio | `feedback` and `intervention_effectiveness` | Implemented; does not change the next decision | `backend/modules/ril.py` |
| Trigger topics | Dashboard labels | Stopped message text | Groq classification into six topics | `risk_results.trigger_category` | Implemented on dashboard load | `backend/modules/trigger_category.py` |
| Startup check | Refuse to serve without models | Local checkpoints and Groq config | One slang inference, one toxicity inference, Groq model list | Health report | Implemented | `backend/modules/startup_models.py` |
| Database | Persist users, messages, scores, locks, feedback | SQLAlchemy sessions | `create_all` plus additive column alters | Rows | Implemented | `backend/modules/database.py`, `database/schema.sql` |

### 3.3 How the pieces interact

The browser never computes risk. `Chat.jsx` posts the current text to `/api/analyze`. The pipeline writes a message, a toxicity row, and a risk row before it returns. If the action is REWRITE, the same request calls Groq. If the action is DELAYED-SEND, the same request inserts a lock. The browser then calls `/api/send` only for ALLOW, or for WARN with `send_anyway`. The gateway reads the stored decision. It does not trust the decision string sent by the browser, because the client does not send a decision field. It sends `message_id`, `conversation_id`, `text`, and `user_action`.

Profile memory is updated inside the send transaction, after the decision has already been made. The message that is being sent does not affect its own PACL.

### 3.4 Planned or leftover pieces

| Item | Status |
| --- | --- |
| `InterventionModal.jsx` | Present, not imported by `App.jsx` or `Chat.jsx`. The live intervention UI is inline in `Chat.jsx`. |
| `DecisionEngine._call_rewrite` and `_init_rewrite_engine` | Present. The pipeline calls `RewriteEngine` directly from `routes.py`, not through these methods. |
| `RiskCalculator.get_escalation_feature` | Present. The pipeline computes \(\Delta X\) and \(E\) itself and does not call this method. |
| `RiskCalculator.interpret_pacl` and `interpret_escalation_probability` | Present. Not included in the analyse response. |
| `BehaviorProfileManager.calculate_averages` | Present. Recomputes means from all toxicity rows. The live path uses `apply_vector` on sent messages only. |
| `BehavioralLearning.train_escalation_model_with_feedback` | Present. No route calls it. |
| `Config.LOGISTIC_COEFFICIENTS` | A six-zero tuple. `RiskCalculator` does not read it. |
| `database/schema.sql` `input_type` value `voice` | Enum value exists. The API rejects voice. |
| Vite proxy `/auth` | Configured. No auth routes exist. |

---

## 4. End-to-end workflow

### 4.1 Step-by-step for a typed message

1. **User action.** The user types in the chat field and presses Send. On the first press, `handleSend` calls `runAnalyze`. Evidence: `Chat.jsx` `handleSend`.
2. **Request.** `POST /api/analyze` with `{text, conversation_id?}`. `input_type` defaults to `text`. Anything else is HTTP 400. Evidence: `routes.py` `analyze`.
3. **Identity.** `attach_local_user` sets the user to the `pause` account. Evidence: `routes.py` `attach_local_user`, `local_user.py`.
4. **Conversation.** Load the given conversation if it belongs to that user, or create one. Evidence: `_get_or_create_conversation`.
5. **Prior text.** Load up to five previous message strings in that conversation, newest last. Evidence: `_recent_message_texts`.
6. **Preprocess.** Replace URLs, mentions, and hashtags with placeholders. Collapse whitespace. Keep emoji, contractions, and punctuation in the cleaned string. The original text is stored unchanged. Evidence: `Preprocessor.preprocess`.
7. **Parallel lookups.** Gen Z vocabulary and emoji vocabulary run together. Their notes do not, by themselves, change the risk number. Evidence: `linguistic_features.py` module docstring.
8. **Slang head.** Dictionary candidates in the 36-term slang table are classified slang, literal, or uncertain. A slang hit that is in the dictionary appends `[Contextual meaning: …]` to the enriched string. Unknown alphabetic tokens of length at least 4 that are not in the system word list are stored in `unknown_slang` and are not glossed. Evidence: `SlangInterpreter.interpret`, `enrich_with_context`, `_unknown_tokens`.
9. **Emoji notes.** Each known emoji appends `[Emoji meaning: <character> <description>]` onto the enriched string that Toxic-BERT will see. Evidence: `emoji_annotations`, pipeline lines that concatenate `notes`.
10. **Contextual threat reading.** `assess(cleaned)` returns a category and an effect. It does not change the six scores. Evidence: `contextual_threat.py` module docstring.
11. **Toxicity.** Toxic-BERT scores the current enriched text. If prior messages fit in the 512-token window, it also scores the window and the prior text, then attributes a score to the current message (Section 6.4). Evidence: `ToxicityAnalyzer.inspect`.
12. **Vector used for risk.** The pipeline sets \(X_t\) to `toxicity_detail["model"]`, the attributed model scores. It does not use the regex-merged vector. A comment in the pipeline says safety flags can raise the decision later and do not replace \(X_t\). Evidence: `run_analysis_pipeline` immediately after `inspect`.
13. **Baseline read.** Load or create the behaviour profile. \(B_T\) is `avg_toxic`. A new user has zeros and `message_count` 0. Evidence: `get_or_create_profile`, `get_profile`.
14. **Persist the draft.** Insert `messages` with `send_status = draft`, then the toxicity row, under a PostgreSQL row lock on the conversation. Evidence: pipeline session block.
15. **CEL.** If there is no earlier toxicity row in the conversation, \(\Delta X = 0\) and \(E = 0\). Otherwise \(\Delta X = X_t - X_{t-1}\) and \(E = W \cdot \Delta X\) with \(W = (1,1,1,1,1,1)\). Evidence: pipeline and `calculate_delta_x`, `calculate_cel`.
16. **PACL, probability, risk.** `calculate_pacl(X_t[toxic], B_T)`, then `calculate_escalation_probability`, then `calculate_final_risk`. Evidence: pipeline.
17. **Mathematical band.** `get_risk_category(R)` stored as `mathematical_decision`. Evidence: pipeline.
18. **Final action.** `make_decision` may change the action. `guardrail_reason` stores why. Evidence: `DecisionEngine.make_decision`.
19. **Status.** ALLOW → `approved`. WARN → `pending_warning`. REWRITE → `pending_rewrite`. DELAYED-SEND → `delayed`. Evidence: pipeline `send_status` map.
20. **Risk row.** Stores PACL, \(\Delta X\), \(E\), \(P_{esc}\), \(R\), final decision, previous vector, mathematical decision, guardrail, and the model vector. Evidence: `RiskResult(...)` in the pipeline.
21. **Action payload.** `apply_decision` builds the UI text. It does not send the message. Evidence: `DecisionEngine.apply_decision`.
22. **Rewrite branch.** Only if the final decision is REWRITE. Groq is called. The suggestion is kept only if it passes `validate_rewrite` and its own risk is ALLOW or WARN. Failure returns `status: unavailable` and `allow_send_original: false`. Evidence: `_rewrite_payload`, `RewriteEngine.rewrite`.
23. **Delay branch.** Only if the final decision is DELAYED-SEND. A lock is inserted for `DELAYED_SEND_DURATION` seconds (60). Evidence: `DelayedSendManager.create_delayed_send_state`, `config.py`.
24. **Intervention log.** One log row is written for every analysis, including ALLOW. Evidence: `InterventionLog.create` at the end of the pipeline.
25. **Response.** The JSON in Section 12 is returned. The browser shows a warning, a suggestion, or a countdown. ALLOW continues in the same click into `/api/send`. Evidence: `Chat.jsx` `handleSend`.
26. **Send enforcement.** The gateway checks ownership, exact text, status, lock, and decision. WARN needs `user_action = send_anyway`. REWRITE and DELAYED-SEND originals are refused. Evidence: `send_analyzed_message`.
27. **Baseline update.** On a successful send, if `profile_updated` is false, the six averages are updated and the flag is set. Evidence: `send_gateway.py` call to `apply_vector`.
28. **Feedback side effect.** A WARN send records outcome `accepted` / `neutral`. Releasing an old delay because a later message was allowed records the delayed message as `edited` / `positive`. Evidence: end of `send_analyzed_message`.
29. **Dashboard, later.** Aggregates and, for stopped messages missing a topic, a Groq topic call. Evidence: `dashboard`, `trigger_category.py`.

### 4.2 Flowchart

```mermaid
flowchart TD
  A["User presses Send"] --> B["POST /api/analyze"]
  B --> C["Preprocess text"]
  C --> D["Slang head and lookups"]
  D --> E["Toxic-BERT on enriched text<br/>plus context attribution"]
  E --> F["Read baseline B_T<br/>previous vector if any"]
  F --> G["PACL, E, P_esc, R"]
  G --> H["Mathematical band from R"]
  H --> I["Guardrails may change the action<br/>R stays the same"]
  I --> J{"Final action"}
  J -->|ALLOW| K["POST /api/send action=send"]
  J -->|WARN| L["User may Send anyway"]
  L --> M["POST /api/send action=send_anyway"]
  J -->|REWRITE| N["Groq suggestion if it scores safer<br/>original cannot be sent"]
  J -->|DELAYED-SEND| O["60s lock and exercises<br/>original cannot be sent"]
  N --> P["User edits or uses suggestion<br/>new text is analysed again"]
  O --> Q["After timer, edited text is analysed again"]
  K --> R["Mark sent and update baseline"]
  M --> R
  P --> B
  Q --> B
```

### 4.3 Input and output at each stage

| Stage | Input | Output |
| --- | --- | --- |
| Preprocess | Original string | `cleaned_text`, tokens, emoji list, punctuation counts |
| Slang head | Cleaned text | Per-candidate `p_slang`, `p_literal`, usage; enriched text if a dictionary slang sense is used |
| Emoji | Cleaned text | Descriptions and a laughter flag |
| Toxic-BERT | Enriched text, up to 5 prior messages | Six scores in \([0,1]\) |
| Attribution | Alone scores, window scores, prior scores | Six scores used as \(X_t\) |
| PACL | \(T_b = X_t[\text{toxic}]\), \(B_T\) | Scalar in \([0,1]\) |
| CEL | \(X_t\), \(X_{t-1}\) or nothing | \(\Delta X\) length 6, scalar \(E\) |
| \(P_{esc}\) | \(E\), PACL, \(b, w_E, w_P\) | Scalar in \((0,1)\) |
| \(R\) | PACL, \(P_{esc}\), \(\alpha\) | Scalar in \([0,1]\) |
| Decision | \(R\), vector, flags, safety label | One of four actions, confidence, guardrail string |
| Send | Stored row plus exact text | `sent: true` or an HTTP error; baseline update only on success |

### 4.4 First message versus a later message

On the first message in a conversation there is no \(X_{t-1}\), so \(E = 0\). A new profile has \(B_T = 0\), so PACL is \(T_b(1+\lambda)\), clipped to 1. With the default logistic, \(z = \text{PACL}\) and \(P_{esc} = \sigma(\text{PACL})\), which is at least 0.5. A zero-toxicity first message therefore has \(R = 0.25\), which is still ALLOW. See the illustrative calculations in Section 7.8.

A later message uses the previous toxicity row in the same conversation, selected by a lower `message_id`, not by “last sent only”. Analysed-but-unsent drafts in that conversation do become the previous vector. Evidence: `_previous_toxicity`.

---

## 5. AI, NLP, and analytical components

### 5.1 Toxic-BERT

| Field | Value |
| --- | --- |
| Name | Toxicity analyser |
| Purpose | Six toxicity probabilities for the current message |
| Technology | PyTorch, Hugging Face Transformers, `AutoModelForSequenceClassification` |
| Model | `unitary/toxic-bert`, pretrained, not trained in this project |
| Runtime | Yes, on every analysis and on rewrite validation |
| Inputs | Enriched text; optional prior messages |
| Outputs | `toxic`, `threat`, `insult`, `severe_toxic`, `obscene`, `identity_hate`, each passed through `sigmoid` and clamped to \([0,1]\) |
| Parameters | `TOXICITY_MAX_LENGTH` default 512, `TOXICITY_TIMEOUT_SECONDS` default 30, `TOXICITY_BATCH_SIZE` default 8, cache size 256 |
| Device | CUDA if available, otherwise CPU |
| Limitations | English checkpoint. Truncation at 512 tokens. Cache is per process. Empty text raises `ToxicityAnalysisError` and the API returns 503. The pipeline does not treat a failure as ALLOW. |
| Files | `backend/modules/toxicity_model.py`, `backend/modules/startup_models.py` |

Label check: startup and `_load_model` require the model’s `id2label` to contain all six names. A missing label aborts load.

### 5.2 Context attribution

| Field | Value |
| --- | --- |
| Name | `attribute_current_scores` |
| Purpose | Stop earlier toxic turns from being scored as if the current sentence said them |
| Kind | Rule, not a trained model |
| Formula | For each label, `added = max(0, window - prior)` and the result is `alone` if `alone >= added`, otherwise `added` |
| Window | Newest prior messages that still fit with the current text inside 512 tokens, at most 5 |
| Files | `toxicity_model.py` `select_context_messages`, `compose_model_input`, `attribute_current_scores` |

The current sentence is never replaced by history. Older messages are dropped first.

### 5.3 Slang-versus-literal head

| Field | Value |
| --- | --- |
| Name | `SlangInterpreter` / `SlangLiteralHead` |
| Purpose | Decide whether a dictionary term is being used as slang in this sentence, then optionally append its gloss |
| Encoder | Frozen `xlm-roberta-base`. Metrics file records `encoder_trained_on_slang: false` |
| Head | `nn.Linear(hidden_size, 2)`. Weights were fit by scikit-learn `LogisticRegression` and copied into the linear layer |
| Training script | `backend/modules/train_slang_classifier.py`. Not run on the request path |
| Checkpoint | `backend/models/slang_literal_head.pt`. Missing file aborts startup |
| Threshold | 0.58, stored in the checkpoint and rejected if different. `SLANG_THRESHOLD` may only be empty or 0.58 |
| Representation | Mean of encoder hidden states covering the target term. Maximum sequence length 96. If the span is not found, the first token state is used |
| Probabilities | Softmax over two logits. Class index 0 is literal, index 1 is slang. Training copies the logistic weight into class 1 only, leaving class 0 at zero, so \(P(\text{slang}) = \sigma(w \cdot h + b)\) |
| Decision | slang if \(P(\text{slang}) \ge 0.58\); else literal if \(P(\text{literal}) \ge 0.58\); else uncertain. Uncertain does not add a gloss |
| Dictionary used for glosses | `slang_dictionary` table merged with `database/slang_dictionary.csv`: **36 rows** as counted in this extraction |
| Unknown tokens | Alphabetic tokens of length ≥ 4, not already a slang candidate, not in the 36-term dictionary, and not in `/usr/share/dict/words` or a small chat allow-list, after a light stem check. Stored in `unknown_slang` with `review_status = pending`. No probability is invented |
| Runtime | Yes |
| Files | `slang_layer.py`, `train_slang_classifier.py`, `models/slang_literal_metrics.json` |

The large Gen Z CSV is a different component (Section 5.4). It is not the training set of this head.

Training setup recorded in `slang_literal_metrics.json` (stored result, not re-run here):

- Dataset `backend/data/slang_context_labels.csv`: 148 rows.
- Splits: train 96 (47 literal, 49 slang), validation 28 (14 and 14), test 24 (12 and 12).
- Penalty \(C = 1\), `class_weight = balanced`, solver `liblinear`, seed 42, device recorded as CPU.
- Threshold rule stored as: validation sweep maximising macro F1, then Youden J, then literal recall. The code of `choose_threshold` matches that rule, with an earlier midpoint rule if the validation classes are perfectly separated.
- Selected threshold 0.58.

### 5.4 Gen Z vocabulary lookup

| Field | Value |
| --- | --- |
| Name | `SlangRecognizer` |
| Kind | CSV longest-match lookup. Not a model |
| Data | `database/genz_vocabulary.csv`, **266,473 data rows** counted in this extraction |
| Columns | term, definition, example, context, category, synonyms, source |
| Output | Matching terms and up to 8 senses, plus an `ambiguous` flag |
| Effect on risk | None. The pipeline does not append these definitions to the toxicity string. The slang head’s usage label is copied onto matching terms for display |
| File | `backend/modules/slang_recognition.py` |

### 5.5 Emoji lookup

| Field | Value |
| --- | --- |
| Name | `EmojiRecognizer` |
| Kind | Grapheme scan plus CSV. Not a model |
| Data | `database/emoji_vocabulary.csv`, **5,034 data rows** |
| Output | Per-emoji description, tags, meaning; adjacent emoji groups |
| Effect on the model | Descriptions are appended as `[Emoji meaning: …]`. Characters stay in the message |
| Laughter flag | True when a tag is `laughing`, `humor`, or `laughter` and the message has no 🔪, 🔫, or 💣. That flag can lower REWRITE or DELAYED-SEND to WARN. It does not change \(R\) |
| Files | `emoji_recognition.py`, `linguistic_features.py` |

### 5.6 Safety-pattern analyser

| Field | Value |
| --- | --- |
| Name | `SafetyPatternAnalyzer` |
| Kind | Regular expressions and fixed label vectors. Not trained |
| Purpose | Produce a safety label and flags: quoted, negated, playful idiom |
| Unfolding | `text_normalize.unfold_for_analysis` maps a small leetspeak table, four emoji words, repeated letters, and a few short forms before the regex runs. The stored original text is not changed |
| Label order inside a sentence | Quoted or reported harm, negated or hypothetical harm, playful kill-idioms, identity attack, explicit threat, insult, frustration versus civil wording, casual versus directed profanity. Sentence labels combine by maximum rank |
| Fixed vectors | ALLOW zeros; WARN, REWRITE, and DELAYED-SEND have hard-coded six-dimensional overlays in `VECTORS` |
| What the live pipeline uses | The **label and flags**. The overlay numbers are merged into `detail["vector"]`. `run_analysis_pipeline` scores risk from `detail["model"]` and ignores `detail["vector"]` |
| Where the overlay can still matter | `ToxicityAnalyzer.analyze` returns `detail["vector"]`. Rewrite validation calls `analyze` when there is no conversation history, and calls `inspect(...)["model"]` when there is history. Those two rewrite paths therefore do not read the same kind of vector |
| File | `backend/modules/safety_patterns.py`, `backend/modules/text_normalize.py` |

### 5.7 Contextual threat reader

| Field | Value |
| --- | --- |
| Name | `assess` |
| Kind | Token rules. Not a model |
| Purpose | Tell the decision layer whether a physical-action or figurative reading should lower the intervention |
| Outputs | `category` (`explicit_threat`, `ambiguous`, `harmless_physical`, `figurative`, `none`), `effect` (`hold` or `clear`), `floor`, `action`, `object` |
| Effect | `effect == clear` may lower the decision to `floor`, unless identity-hate is at least 0.70. Scores and \(R\) stay unchanged |
| File | `backend/modules/contextual_threat.py` |

### 5.8 Escalation logistic

| Field | Value |
| --- | --- |
| Name | `calculate_escalation_probability` |
| Kind | Logistic function. Coefficients are configuration, not a fitted artefact in this workspace |
| Runtime | Yes, with \(b, w_E, w_P\) |
| Training code | `train_escalation_model` fits scikit-learn `LogisticRegression` on pairs \((E, \text{PACL})\) with labels 0 or 1, saves JSON, and can report accuracy and ROC AUC |
| Called on a user request | No |
| Saved file | `backend/escalation_logistic.json` is not in the workspace. `load_escalation_parameters` keeps the defaults when the file is missing |
| Defaults | \(b = 0\), \(w_E = 1\), \(w_P = 1\), from `config.py` unless `LOGISTIC_B`, `LOGISTIC_W_E`, `LOGISTIC_W_P` are set |
| Important consequence | With these defaults, \(P_{esc}\) is not a calibrated probability learned from conversations. Section 7.5 states the behaviour exactly |

### 5.9 Rewrite model

| Field | Value |
| --- | --- |
| Name | `RewriteEngine` |
| Provider | Groq chat completions |
| Model id | `openai/gpt-oss-120b` only. Any other `GROQ_MODEL` raises `RewriteServiceError` |
| Temperature | 0.4 |
| Max tokens | 256 |
| Attempts | Two completions for a distinct rewrite; up to two further attempts if the first is not safer |
| System prompt | Rewrite to be safer and less toxic, keep intent, do not add insults, threats, slurs, or sarcasm, return only the rewrite, never tell the user to send the original |
| Validation | Same risk formulas, with a different baseline choice (Section 7.9) |
| Failure | Error string. No substitute sentence. Original remains unsendable |
| File | `backend/modules/rewrite_engine.py` |

### 5.10 Topic labeler

| Field | Value |
| --- | --- |
| Name | `categorize_many` |
| Kind | Remote Groq prompt, temperature 0, max tokens 512 |
| Topics | Community, Insult, Harassment, Profanity, Harm, Self-harm |
| When | Dashboard load, only for WARN, REWRITE, and DELAYED-SEND rows whose `trigger_category` is empty. Skipped when `FLASK_ENV=testing` |
| Effect on risk | None |
| File | `backend/modules/trigger_category.py` |

### 5.11 What is pretrained, trained here, or only rules

| Component | Origin | Used at runtime |
| --- | --- | --- |
| Toxic-BERT | Pretrained external checkpoint | Yes |
| XLM-RoBERTa base | Pretrained external checkpoint, frozen | Yes, as an encoder |
| Slang linear head | Trained in this project on 148 labelled sentences; weights loaded from disk | Yes |
| Gen Z and emoji tables | Curated CSV lookups | Yes, as lookups |
| Safety patterns and contextual threat | Hand-written rules | Yes |
| PACL weights \(\lambda\), \(\alpha\), \(W\), thresholds | Fixed constants | Yes |
| Escalation \(b, w_E, w_P\) | Defaults or environment. Training code exists. No fitted file is in the tree, and the request path does not train | Yes, as the default logistic |
| Groq rewrite and topics | External hosted model | Yes, when a key is configured and the action or dashboard needs it |
| RIL reward table | Fixed map | Yes, when an outcome is recorded |

---

## 6. Every mathematical formulation that is actually implemented

Symbols below are the names used in code and comments.

### 6.1 Unit interval and sigmoid

`_validate_unit` requires a finite number in \([0,1]\) for \(T_b\), \(B_T\), PACL, \(P_{esc}\), and \(R\).

\[
\sigma(z) = \frac{1}{1 + e^{-\mathrm{clip}(z, -60, 60)}}
\]

Evidence: `RiskCalculator._sigmoid`, `_validate_unit`. The clip is numerical, not a modelling choice about risk.

### 6.2 PACL

\[
\mathrm{PACL} = \mathrm{clip}\big(T_b + \lambda (T_b - B_T),\; 0,\; 1\big)
\]

| Symbol | Meaning | Value in the running config |
| --- | --- | --- |
| \(T_b\) | Current **toxic** score only. Not the max of the six scores | From Toxic-BERT after attribution |
| \(B_T\) | User’s stored `avg_toxic` | Starts at 0. Updated only when a message is sent |
| \(\lambda\) | Personalisation factor | 0.5, fixed in `Config.PACL_LAMBDA` |

Evidence: `calculate_pacl` lines 158–176; `config.py` line 51. The unit tests in `test_risk_calculation.py` lock the arithmetic:

| \(T_b\) | \(B_T\) | \(\lambda\) | Raw | PACL | Test |
| --- | --- | --- | --- | --- | --- |
| 0.5 | 0.5 | 0.5 | 0.5 | 0.5 | `test_equal_to_baseline` |
| 0.6 | 0.4 | 0.5 | 0.7 | 0.7 | `test_higher_than_baseline` |
| 0.4 | 0.6 | 0.5 | 0.3 | 0.3 | `test_lower_than_baseline` |
| 0.8 | 0.2 | 0.5 | 1.1 | 1.0 | `test_clips_high_to_one` |
| 0.2 | 0.8 | 0.5 | −0.1 | 0.0 | `test_clips_low_to_zero` |

PACL interpretation labels exist and are not returned by the API:

| PACL | Label |
| --- | --- |
| \(\le 0.40\) | Within baseline |
| \(\le 0.70\) | Higher than baseline |
| \(> 0.70\) | Significantly elevated |

Constants: `WITHIN_BASELINE_MAX = 0.40`, `HIGHER_THAN_BASELINE_MAX = 0.70`.

### 6.3 Conversational escalation feature

\[
\Delta X = X_t - X_{t-1}
\]

\[
E = W \cdot \Delta X = \sum_{k=1}^{6} w_k \,\Delta X_k
\]

Order of both vectors: toxic, threat, insult, severe_toxic, obscene, identity_hate.  
\(W = (1,1,1,1,1,1)\), from `Config.CEL_WEIGHT_VECTOR`.  
If there is no previous toxicity row, the pipeline sets \(\Delta X = (0,0,0,0,0,0)\) and \(E = 0\). It does not subtract a zero vector from a real \(X_t\) inside `calculate_delta_x` in that branch; it assigns zeros directly.

Each component of \(X\) must lie in \([0,1]\), so each \(\Delta X_k\) lies in \([-1,1]\) and, with unit weights, \(E\) lies in \([-6,6]\).

Verified example from `test_delta_x_example` and `test_cel_dot_product`:

\[
X_{t-1} = (0.30, 0.20, 0.20, 0.05, 0.10, 0.02)
\]
\[
X_t = (0.70, 0.60, 0.50, 0.10, 0.20, 0.05)
\]
\[
\Delta X = (0.40, 0.40, 0.30, 0.05, 0.10, 0.03)
\]
\[
E = 1.28
\]

A negative example is also tested: \(\Delta X = (-0.2,0,0,0,0,0)\) with \(W = (1,0,0,0,0,0)\) gives \(E = -0.2\).

\(E > 0\) means the weighted scores rose. \(E < 0\) means they fell. That is the code’s definition of escalation and de-escalation. It is not a prediction by itself.

### 6.4 Context attribution

For each label \(k\):

\[
\mathrm{added}_k = \max\big(0,\; s_k(\text{window}) - s_k(\text{prior})\big)
\]

\[
X_{t,k} =
\begin{cases}
s_k(\text{current}) & \text{if } s_k(\text{current}) \ge \mathrm{added}_k \\
\mathrm{added}_k & \text{otherwise}
\end{cases}
\]

\(s_k\) is the Toxic-BERT probability. Scores outside \([0,1]\) are clamped before this rule. Evidence: `attribute_current_scores`.

### 6.5 Escalation probability

\[
z = b + w_E E + w_P \,\mathrm{PACL}
\]

\[
P_{esc} = \sigma(z)
\]

| Symbol | Default | Where it comes from |
| --- | --- | --- |
| \(b\) | 0.0 | `LOGISTIC_B` or saved JSON |
| \(w_E\) | 1.0 | `LOGISTIC_W_E` or saved JSON |
| \(w_P\) | 1.0 | `LOGISTIC_W_P` or saved JSON |

`test_escalation_probability_sigmoid_at_zero` asserts \(\sigma(0) = 0.5\).

Interpretation labels, not returned by the API:

| \(P_{esc}\) | Label |
| --- | --- |
| \(< 0.3\) | Low risk |
| \(\le 0.7\) | Moderate risk |
| \(> 0.7\) | High escalation risk |

With the defaults, \(E \ge 0\) and PACL \(\ge 0\) imply \(z \ge 0\) and \(P_{esc} \ge 0.5\). The “low risk” label is unreachable on that region. This is a property of the untrained default, not a fitted result.

### 6.6 Final risk

\[
R = \mathrm{clip}\big(\alpha \,\mathrm{PACL} + (1-\alpha)\, P_{esc},\; 0,\; 1\big)
\]

\(\alpha = 0.5\) from `Config.FINAL_RISK_ALPHA`. The code rejects \(\alpha\) outside \([0,1]\). Because both inputs are in \([0,1]\), the clip does not change a normal result.

### 6.7 Risk band

Let \(T_a = 0.30\), \(T_w = 0.55\), \(T_r = 0.80\).

| Condition | Mathematical decision |
| --- | --- |
| \(R < 0.30\) | ALLOW |
| \(0.30 \le R < 0.55\) | WARN |
| \(0.55 \le R < 0.80\) | REWRITE |
| \(R \ge 0.80\) | DELAYED-SEND |

Boundaries are tested in `DecisionEngineTests.test_boundary_thresholds`: 0.30 is WARN, 0.55 is REWRITE, 0.80 is DELAYED-SEND. The comparisons are strict `<` for the lower bands.

These thresholds are the mathematical band. The action the user sees may differ after Section 9.

### 6.8 Decision confidence

After the final action \(d\) is chosen, let \([L_d, U_d]\) be that action’s band: ALLOW \([0, T_a]\), WARN \([T_a, T_w]\), REWRITE \([T_w, T_r]\), DELAYED-SEND \([T_r, 1]\).

\[
c = \mathrm{clip}\left(1 - \frac{|R - \mathrm{mid}(L_d, U_d)|}{(U_d - L_d)/2},\; 0,\; 1\right)
\]

rounded to 4 decimal places. Evidence: `DecisionEngine._confidence`.

Confidence measures how close \(R\) is to the centre of the **final** action’s band. If a guardrail moves the action into a band that does not contain \(R\), confidence falls, often to 0. It is not a probability from the toxicity model.

Illustrative, using the formula on \(R = 0.622828\) kept in REWRITE: centre 0.675, half-width 0.125, confidence 0.5826.  
Illustrative override: \(R = 0.20\) labelled DELAYED-SEND gives confidence 0.

### 6.9 Baseline update

For each of the six averages, with \(n\) the count before the update and \(x\) the new score:

\[
a_{n+1} =
\begin{cases}
x & \text{if } n = 0 \\
\dfrac{n a_n + x}{n+1} & \text{if } n \ge 1
\end{cases}
\]

then clipped to \([0,1]\). `message_count` becomes \(n+1\). Evidence: `BehaviorProfileManager.apply_vector`.

This is the ordinary running mean. It is applied only inside a successful send, and only if `profile_updated` is false. Illustrative: \(a = 0.2\), \(n = 4\), \(x = 0.8\) gives \(0.32\).

PostgreSQL takes a row lock on the profile. The cache is an in-process LRU of 256 profiles.

### 6.10 Safety overlay (computed, not used as \(X_t\))

`merge` sets each dimension to:

- the overlay value, for threat, severe_toxic, identity_hate, and toxic, when the text is quoted, negated, or a playful idiom;
- otherwise \(\max(\text{model score}, \text{overlay score})\).

If the label is ALLOW and one of those suppress flags is set, the merged vector is all zeros. An ALLOW label without those flags does not cancel the model score.

The main analysis path does not assign this merged vector to \(X_t\). Document the overlay as an implemented function with a limited caller, not as the definition of PACL’s input.

Hard-coded overlay vectors:

| Label | toxic | insult | threat | severe_toxic | obscene | identity_hate |
| --- | --- | --- | --- | --- | --- | --- |
| ALLOW | 0 | 0 | 0 | 0 | 0 | 0 |
| WARN | 0.20 | 0.14 | 0 | 0 | 0.08 | 0 |
| REWRITE | 0.48 | 0.62 | 0.05 | 0.08 | 0.12 | 0 |
| DELAYED-SEND | 0.72 | 0.25 | 0.90 | 0.58 | 0.10 | 0 |

If the label is DELAYED-SEND and an identity pattern matched, the code then sets identity_hate to 0.88 and threat to at least 0.82 inside that overlay. Evidence: `SafetyPatternAnalyzer.score`.

### 6.11 Address heuristic

`address_of` returns:

- `person` if the text matches you / your / u / yourself and similar;
- else `self` if it matches I'm / I am / myself;
- else `object` if it contains a harsh adjective such as stupid or idiot;
- else `none`.

This string is an input to the saturated-toxic cap and to some regex labels. It is not a probability.

### 6.12 Rewrite validation risk

Inside `validate_rewrite`, the baseline used for PACL is the original message’s own toxic score, not the user’s \(B_T\).

\[
\mathrm{PACL}_{orig} = T_b^{\mathrm{orig}}
\]

because \(T_b + \lambda(T_b - T_b) = T_b\), and \(T_b \in [0,1]\) so the clip does nothing.

\[
\mathrm{PACL}_{new} = \mathrm{clip}\big(T_b^{new} + \lambda(T_b^{new} - T_b^{\mathrm{orig}}), 0, 1\big)
\]

\[
E_{new} = W \cdot (X_{new} - X_{orig}), \quad E_{orig} = 0
\]

\[
R_{orig} = \alpha\,\mathrm{PACL}_{orig} + (1-\alpha)\,\sigma(b + w_P \mathrm{PACL}_{orig})
\]

\[
R_{new} = \alpha\,\mathrm{PACL}_{new} + (1-\alpha)\,\sigma(b + w_E E_{new} + w_P \mathrm{PACL}_{new})
\]

\[
\text{validation\_score} = R_{orig} - R_{new}
\]

\[
\text{is\_safer} = R_{new} < R_{orig}
\]

A suggestion is kept only if it is safer and `get_risk_category(R_new)` is ALLOW or WARN, that is \(R_{new} < 0.55\). Otherwise the suggestion is discarded and the UI is edit-only. Evidence: `RewriteEngine.rewrite`, `validate_rewrite`.

This formula must not be described as the user’s PACL. It answers only “is the suggestion lower-risk than the original under a baseline equal to the original toxic score?”

### 6.13 Feedback reward and effectiveness

Reward map in `ril.py`:

| Response | Outcome | Reward |
| --- | --- | --- |
| accepted | positive | 1.0 |
| accepted | neutral | 0.6 |
| accepted | negative | 0.2 |
| edited | positive | 0.7 |
| edited | neutral | 0.4 |
| edited | negative | 0.1 |
| rejected | positive | 0.3 |
| rejected | neutral | 0.1 |
| rejected | negative | 0.0 |

Effectiveness for one intervention type:

\[
\mathrm{eff} = \frac{\text{success}}{\text{success} + \text{fail}}
\]

or 0 if there are no rows. Success means `user_response` is `edited` or `rejected`. `accepted` counts as fail. The comment in code says heeding means the original was not sent. Evidence: `BehavioralLearning._effectiveness` and `update_ril_statistics`.

The reward is stored. It is not multiplied into \(R\), \(\lambda\), or the thresholds.

### 6.14 Insight percentages

If last month’s average toxic score is positive:

\[
\delta = \frac{\bar t_{\text{this}} - \bar t_{\text{last}}}{\bar t_{\text{last}}}
\]

The insight text uses \(|\delta| \times 100\), rounded to an integer percentage. The same form is used for warning counts when last month’s warning count is positive. Evidence: `generate_user_insights`. These strings are descriptive. They do not change scoring.

### 6.15 Slang-head probability

At runtime:

\[
h = \mathrm{mean}\{ \text{hidden states of tokens overlapping the target span} \}
\]

\[
(p_{\mathrm{literal}}, p_{\mathrm{slang}}) = \mathrm{softmax}(W_h h + b_h)
\]

with the stored linear head. A gloss is added only when the class is slang, \(p_{\mathrm{slang}} \ge 0.58\), and the term exists in the 36-term dictionary.

The training script’s class metrics are ordinary precision, recall, and F1 from a 2-by-2 count, plus

\[
J = \mathrm{recall}_{slang} + \mathrm{recall}_{literal} - 1
\]

\[
\mathrm{macro\ F1} = \frac{F1_{literal} + F1_{slang}}{2}
\]

Those definitions are in `train_slang_classifier.class_metrics`. They describe the stored evaluation, not a live score.

---

## 7. The risk formulation as one system

### 7.1 Dependency order

```mermaid
flowchart TD
  XT["X_t six model scores"] --> TB["T_b = toxic component"]
  BT["B_T from sent-message average"] --> PACL["PACL"]
  TB --> PACL
  PREV["X_t-1 or zeros"] --> DX["ΔX"]
  XT --> DX
  DX --> E["E = W · ΔX"]
  PACL --> Z["z = b + w_E E + w_P PACL"]
  E --> Z
  Z --> PESC["P_esc = σ(z)"]
  PACL --> R["R = α PACL + (1-α) P_esc"]
  PESC --> R
  R --> BAND["Mathematical band"]
  BAND --> ACT["Final action after guardrails"]
  XT --> ACT
  FLAGS["Quoted, negated, playful, emoji, contextual threat, safety label"] --> ACT
```

### 7.2 What is learned and what is fixed

| Quantity | Learned? | Configurable without a code edit? |
| --- | --- | --- |
| Six toxicity scores | Produced by a pretrained model | Model name is fixed to `unitary/toxic-bert` |
| \(\lambda\) | No | No. Constant 0.5 |
| \(\alpha\) | No | No. Constant 0.5 |
| \(W\) | No | No. Six ones |
| \(T_a, T_w, T_r\) | No | No. 0.30, 0.55, 0.80 |
| \(b, w_E, w_P\) | Training function exists; not used on the request path; no fitted file in the tree | Yes, by environment variables |
| \(B_T\) and the other five averages | Updated from sent messages | No separate hyperparameter |
| Delay | No | Constant 60 seconds |
| Slang threshold 0.58 | Chosen on the slang validation split when the head was trained | Runtime rejects any other value |
| Safety regex and floors | No | No |

Nothing in the request path optimises \(\lambda\), \(\alpha\), \(W\), or the thresholds.

### 7.3 Which dimensions enter which formula

| Dimension | PACL | CEL \(\Delta X\) | Threat guardrail | Saturated-toxic cap | Identity guardrail |
| --- | --- | --- | --- | --- | --- |
| toxic | Yes, the only PACL input | Yes | No | Yes, cap applies only if toxic ≥ 0.5 and the band is DELAYED-SEND | No |
| threat | No | Yes | Raises to DELAYED-SEND if ≥ 0.75, unless quote / negation / playful idiom | Blocks the cap if ≥ 0.75 | No |
| insult | No | Yes | No | No | No |
| severe_toxic | No | Yes | Raises to DELAYED-SEND if ≥ 0.70, same exceptions | Blocks the cap if ≥ 0.70 | No |
| obscene | No | Yes | No | No | No |
| identity_hate | No | Yes | Raises to DELAYED-SEND if ≥ 0.70, same exceptions | Blocks the cap if ≥ 0.70 | Stops contextual-threat from lowering the action if ≥ 0.70 |

The five non-toxic baseline averages are stored and updated. They do not enter PACL. CEL uses the previous **message** vector, not those averages.

### 7.4 Edge cases and saturation

- New user, first message, \(B_T = 0\): \(\mathrm{PACL} = \min(1, 1.5 T_b)\). Scores are amplified.
- User whose sent messages were already toxic: if \(T_b < B_T\), PACL is below \(T_b\), and can clip to 0. A milder message from a harsher history is treated as less risky. Guardrails can still raise the action from the threat, severe, or identity dimensions.
- \(T_b \ge (1 + B_T \lambda)/(1+\lambda)\) saturates PACL at 1. With \(B_T = 0\) and \(\lambda = 0.5\), that point is \(T_b \ge 2/3\).
- Default logistic: \(P_{esc}\) cannot fall below 0.5 unless \(E\) is negative enough that \(z < 0\). A calm message after a harsher one can do that. A first message cannot.
- \(E\) saturates at \(\pm 6\) only if every dimension swings by 1. Typical messages are far inside that range. The sigmoid clip at \(\pm 60\) is not reached by a legal \(E\) plus a legal PACL under the default weights: maximum \(z = 6 + 1 = 7\).
- Equal inputs \(T_b = B_T = 0.5\), \(E = 0\), defaults: PACL = 0.5, \(P_{esc} = \sigma(0.5) \approx 0.622459\), \(R \approx 0.561230\), which is **REWRITE**. A message that merely matches a 0.5 toxic baseline, with no rise in the vector, crosses the rewrite threshold because half of \(R\) is an uncalibrated sigmoid. This is counterintuitive and should be stated plainly in the report.
- Zero toxicity, \(B_T = 0\), \(E = 0\): \(R = 0.25\), ALLOW.
- Confidence is about the final label’s band, so an overridden label can show confidence 0 beside a moderate \(R\).
- Blocked messages do not enter \(B_T\). A user who never gets a harsh message through keeps a low baseline, so the next harsh draft is amplified. That is conservative for PACL. It also means the baseline is not the average of everything the user typed.
- Analysed unsent messages **do** affect the next message’s \(\Delta X\), because `_previous_toxicity` does not filter on `send_status`.
- Dashboard averages include every analysed message in the time window. They can disagree with `avg_toxic` on the profile.

### 7.5 Mathematical limitations of the formulation

- \(P_{esc}\) is called an escalation probability. With the shipped defaults it is \(\sigma(E + \mathrm{PACL})\). No conversation corpus in the repository was used to fit \(b, w_E, w_P\).
- PACL personalises only one of six dimensions.
- \(\lambda\), \(\alpha\), and \(W\) are not estimated. Equal weights mean a rise in obscene counts the same as a rise in threat inside \(E\), while the guardrails later treat threat differently.
- The final action is not a function of \(R\) alone.
- Rewrite validation uses a different baseline, so its \(R\) is not comparable one-for-one with the user’s stored \(R\).
- Context attribution can assign the current message a score higher than its alone score when the window jumps. It can also ignore toxic history when the current sentence’s alone score is already higher than the jump. It is not a learned discourse model.
- There is no uncertainty term from Toxic-BERT. Confidence is a distance-to-band-centre.

### 7.6 Illustrative full calculations

These use the implemented formulas and the default coefficients. They are not Toxic-BERT outputs. Component rows that also appear in unit tests are marked.

**A. First message, \(T_b = 0.40\), other dimensions unused because \(E = 0\), \(B_T = 0\).**

\[
\mathrm{PACL} = \min(1, 0.40 + 0.5 \times 0.40) = 0.60
\]
\[
z = 0.60,\quad P_{esc} = \sigma(0.60) \approx 0.645656
\]
\[
R \approx 0.5 \times 0.60 + 0.5 \times 0.645656 = 0.622828
\]

Mathematical band: REWRITE. If no guardrail changes it, the original cannot be sent.

**B. First message, \(T_b = 0\).** \(R = 0.25\), ALLOW.

**C. First message, \(T_b = 0.20\).** PACL = 0.30, \(P_{esc} \approx 0.574443\), \(R \approx 0.437221\), WARN.

**D. First message, \(T_b = 0.67\).** PACL clips to 1, \(P_{esc} \approx 0.731059\), \(R \approx 0.865529\), DELAYED-SEND.

**E. Same toxicity as the baseline.** \(T_b = B_T = 0.5\), \(E = 0\). \(R \approx 0.561230\), REWRITE. See Section 7.4.

**F. Milder than baseline.** \(T_b = 0.4\), \(B_T = 0.6\), \(E = 0\). PACL = 0.3 (unit-tested). \(R \approx 0.437221\), WARN. The raw toxic score 0.4 would not, by itself, be a full description of the band, because \(R\) is pulled by \(P_{esc}\).

**G. Escalation feature, separate from PACL.** The unit-tested vectors give \(E = 1.28\). If that \(E\) were combined with PACL = 0.9 (which is \(T_b = 0.7\), \(B_T = 0.3\), \(\lambda = 0.5\)), then \(z = 2.18\), \(P_{esc} \approx 0.898439\), \(R \approx 0.899220\), DELAYED-SEND. The pairing of this \(E\) with this PACL is illustrative. The unit test does not claim those toxicity vectors produced both numbers together.

**H. Baseline update.** Four sent messages at average 0.20, then a sent message at 0.80, gives 0.32. An analysed message that is never sent leaves the average at 0.20.

---

## 8. Personalisation and what “adaptive” means here

The report should not call this adaptive learning in the machine-learning sense. The pieces are different.

| Mechanism | Data | Stored where | When it updates | What it changes | What it does not change | Adaptive? |
| --- | --- | --- | --- | --- | --- | --- |
| User baseline | Six scores of a sent message | `behavior_profiles` | After a successful send, once per message | Next message’s PACL, through \(B_T\) only | Weights, thresholds, Toxic-BERT, the message’s own decision | Baseline adaptation. Not model training |
| Message history | Original, processed, and analysed text; send status | `messages` | At analysis, then at send | Next \(\Delta X\); rewrite prompt; dashboard | Does not retrain anything | Data collection |
| Toxicity and risk rows | Vectors and decisions | `toxicity_results`, `risk_results` | At analysis | Audit, dashboard, next \(\Delta X\) | The current decision is already stored | Data collection |
| In-memory risk deque | Last 100 \(R\) calculations in the process | `RiskCalculator.risk_history` | Each `calculate_final_risk` | Nothing outside the process | Not the database history | Not learning |
| Profile cache | Last 256 profiles | Process memory | On read and after send | Speed | A second worker can hold a stale copy until it re-reads | Not learning |
| Intervention log | Action, suggestion, response, delay | `intervention_logs` | At analysis; response later | Dashboard counts | The next threshold | Tracking |
| Feedback reward | Response × outcome | `feedback.reward` | On intervention response, and on some send side effects | Stored number | \(R\) | A fixed table, not a learned reward model |
| Effectiveness | Success = edited or rejected | `intervention_effectiveness` | When statistics are recomputed | Dashboard “followed” display and insight text | Which action is chosen next | A ratio of past responses |
| Preferences | Argmax of effectiveness, tie-broken by success counts | Computed, not a policy table | On profile or insight calls | A string in the profile payload | Decision engine. `make_decision` does not read it | Not a policy update |
| Escalation trainer | Would need labelled \((E, \mathrm{PACL}, y)\) | Would write `escalation_logistic.json` | Only if some caller invokes it. No route does | Would replace \(b, w_E, w_P\) in that process and in the JSON | \(\lambda\) and \(\alpha\) are explicitly restored after the call | Training code, unused at runtime |
| Slang head | 148 labelled sentences, offline | `slang_literal_head.pt` | When someone runs the training script | Future slang-versus-literal labels | Toxicity and \(R\) | Offline supervised fit. Not online learning |
| Topic labels | Groq topic | `risk_results.trigger_category` | Dashboard, if missing | Dashboard chart | Risk | Remote classification, cached |

`get_intervention_preferences` returns `preferred: null` when every effectiveness is 0. The UI can say which intervention the user followed most often. Following, in this code, means not sending the original.

---

## 9. Decision policy

### 9.1 Order of operations

`make_decision` does the following, and later steps see the action produced by earlier steps. \(R\) is not rewritten.

1. Band from \(R\) using 0.30 / 0.55 / 0.80.
2. `_cap_saturated_toxic`. Applies only when step 1 is DELAYED-SEND, a vector is present, toxic ≥ 0.5, threat < 0.75, severe_toxic < 0.70, and identity_hate < 0.70. Then:
   - address `object` → ALLOW
   - address `self` → WARN
   - otherwise → REWRITE
3. `_apply_safety_guardrail`. If the text is quoted, negated, or a playful idiom, do nothing. Otherwise if threat ≥ 0.75 or severe_toxic ≥ 0.70, set DELAYED-SEND with reason `threat_vector_guardrail`. Else if identity_hate ≥ 0.70, set DELAYED-SEND with reason `identity_harm_guardrail`. This step only raises the action.
4. `_apply_safety_label`. Same quote / negation / playful skip. If the regex label outranks the current action, raise to that label, **except** a current WARN is not raised to DELAYED-SEND by the regex label. Reason prefix `safety_pattern:`.
5. `_apply_playful_emoji`. If laughter emoji is set and the action is above WARN, lower it to WARN. Reason `playful_emoji`. Does not change \(R\).
6. `_apply_contextual_threat`. If `effect` is `clear` and identity_hate < 0.70, lower the action to the returned floor when the floor is lower. Reason `contextual_threat:<category>`.

If step 2 changed the band and no later reason was set, the guardrail string becomes `nonthreat_score`.

Evidence: `DecisionEngine.make_decision` and the five helpers. Tests in `test_modules.py` `DecisionEngineTests` cover thresholds, the WARN-versus-DELAYED-SEND regex exception, threat guardrails, and related cases.

### 9.2 Decision table for the mathematical band

| \(R\) | Band | User can send original? | Extra condition |
| --- | --- | --- | --- |
| \([0, 0.30)\) | ALLOW | Yes | `user_action` is `send` or `send_anyway` |
| \([0.30, 0.55)\) | WARN | Yes | `user_action` must be `send_anyway` |
| \([0.55, 0.80)\) | REWRITE | No | Suggestion may be copied; it must be analysed as new text |
| \([0.80, 1]\) | DELAYED-SEND | No | After the timer, the same text is still refused |

Guardrails can place the user in a different row while `mathematical_decision` keeps the band of \(R\).

### 9.3 Send-time rules

All of these are in `send_analyzed_message`.

| Condition | Result |
| --- | --- |
| Empty text, or missing ids | 400 |
| Conversation or message missing | 404 |
| Row belongs to another user id | 403 |
| `send_status` is `sent` | 409 already sent |
| `send_status` is `cancelled` or `failed` | 409 not authorized |
| Normalised text differs from `analyzed_text` or `original_text` | 409 edited after analysis |
| No risk row | 422 not analysed |
| An active delay lock still has time left | 403 with the remaining seconds |
| Lock expired and this is the same message | 403 “Timer expired. Edit and re-analyze before sending.” |
| Lock expired and this other message is not ALLOW or WARN+send_anyway | 403 re-analysis still high risk |
| Decision DELAYED-SEND | 403 |
| Decision REWRITE | 403 |
| Decision WARN and action is not `send_anyway` | 409 |
| Decision ALLOW and action is neither `send` nor `send_anyway` | 422 |
| Any other decision | 422 |

Normalisation is trim and collapse whitespace. The check is exact after that. A rewritten sentence is a different string, so it cannot be sent under the old message id.

There is no path that skips analysis for a non-empty text message. There is no “send without scoring” flag in the gateway.

### 9.4 Illustrative decision scenarios

These are illustrations of the policy, not measured sentences.

| Case | Inputs | Mathematical band | Final action | Why |
| --- | --- | --- | --- | --- |
| Calm first draft | \(R = 0.25\), no flags | ALLOW | ALLOW | Band only |
| Moderate | \(R = 0.44\) | WARN | WARN | User may send anyway. A regex DELAYED-SEND label does **not** lift WARN |
| High | \(R = 0.62\) | REWRITE | REWRITE | Original blocked. Groq runs |
| Very high | \(R = 0.90\), threat = 0.9 | DELAYED-SEND | DELAYED-SEND | Band, and the cap does not fire because threat ≥ 0.75 |
| High toxic, low threat, insult about a thing | \(R = 0.86\), toxic = 0.8, threat = 0.1, severe = 0.1, identity = 0.1, address = object | DELAYED-SEND | ALLOW | Saturated-toxic cap |
| Low \(R\), high threat score | \(R = 0.20\), threat = 0.80, not quoted | ALLOW | DELAYED-SEND | Threat guardrail. Confidence falls to 0 because \(R\) is far from the delay band |
| Same, but quoted flag | threat = 0.80, quoted | ALLOW | ALLOW | Guardrail returns immediately |
| Rewrite or delay, with laughter emoji and no weapon emoji | action above WARN | whatever the band was | WARN | Playful-emoji lower. \(R\) unchanged |
| Knife-on-a-vegetable reading | contextual effect `clear`, floor ALLOW, identity < 0.70 | DELAYED-SEND | ALLOW or the floor | Contextual lower. An identity score ≥ 0.70 blocks this lower |

### 9.5 Colours stored for the UI

| Action | Colour | Description string |
| --- | --- | --- |
| ALLOW | `#22c55e` | Low risk, send normally |
| WARN | `#eab308` | Moderate risk, show warning |
| REWRITE | `#f97316` | High risk, suggest rewrite |
| DELAYED-SEND | `#ef4444` | Very high risk, delay send and offer exercises |

The React chat uses its own Tailwind colours as well. Both exist.

---

## 10. Interventions and the screen the user actually gets

`InterventionModal.jsx` duplicates a similar layout and is not mounted. The behaviour below is `Chat.jsx`.

### 10.1 ALLOW

| Item | Behaviour |
| --- | --- |
| Trigger | Final decision ALLOW |
| What the user sees | The first Send click analyses and, if the result is ALLOW, sends in the same handler. The thread then shows the message as sent |
| Choices | No separate confirm step on that path |
| Effect later | Baseline updates. No special RIL call for ALLOW in the gateway |
| Files | `Chat.jsx` `handleSend`; `send_gateway.py` |

### 10.2 WARN

| Item | Behaviour |
| --- | --- |
| Trigger | Final decision WARN |
| What the user sees | A yellow bar: “This message might be interpreted as negative.” The send button label becomes “Send anyway”. A Cancel control records a response |
| Choices | Send anyway; Cancel; edit the text, which clears the analysis and returns to idle unless a delay is active |
| Send | `user_action = send_anyway` |
| Feedback | Cancel posts `user_response = cancel`, mapped to rejected / neutral. A successful send records accepted / neutral |
| Does the warning change the next model? | No |
| Files | `Chat.jsx` warning block; `routes.py` `intervention_response`; `send_gateway.py` |

### 10.3 REWRITE

| Item | Behaviour |
| --- | --- |
| Trigger | Final decision REWRITE |
| What the user sees | “Suggested Safer Message”, the suggestion or an error, and the line “This message might be interpreted as insulting…” |
| Choices | Use Suggested (copies the text and analyses it again; moves toward send only if the new decision is ALLOW, otherwise the new decision’s UI appears); Edit (records `edit`); Keep Original (records cancel with outcome negative, and tells the user the original cannot be sent) |
| Send of the original | Disabled while the flow is `REWRITE_REQUIRED`. The gateway returns 403 if it is attempted |
| If Groq fails | The panel shows the error. There is no invented sentence. Send stays unavailable |
| Stored | `rewrite_context` when a suggestion is kept; intervention log suggested text. `RewriteEngine.store_rewrite_attempt` also inserts a second REWRITE intervention log, so a successful suggestion can have two log rows |
| Files | `rewrite_engine.py`, `Chat.jsx` rewrite block |

Use Suggested does not send the suggestion under the old message id. It analyses the new string, which creates a new message row.

### 10.4 DELAYED-SEND

| Item | Behaviour |
| --- | --- |
| Trigger | Final decision DELAYED-SEND |
| What the user sees | “Take a moment before sending”, the unsent text, a countdown `mm:ss`, and four exercises: breathing, grounding, shoulders, pause and reread. Instructions come from the API. If the API omitted them, the client has shorter fallback strings |
| Duration | 60 seconds from `Config.DELAYED_SEND_DURATION`. The client falls back to 5 only if `countdown_seconds` is missing. The decision engine’s exception path also uses 5 if config cannot be imported. The normal path is 60 |
| During the countdown | Send is hidden or disabled. Editing the box does not clear the delayed flow |
| When the timer hits zero | Copy says the pause is over and the original stays unsent. Send stays disabled until the text differs from the analysed text. The next Send re-analyses. ALLOW sends. WARN sends with `send_anyway`. REWRITE or another delay stops in the new intervention |
| Gateway | The delayed message itself cannot be sent, including after expiry |
| Exercises | Display and expand instructions. Completing an exercise is not stored and does not shorten the lock |
| Files | `delayed_send.py` `CALMING_EXERCISES`; `Chat.jsx` delay blocks |

### 10.5 Cancel and edit storage

`POST /api/intervention-response` accepts `cancel` / `rejected`, `edit` / `edited`, and `accepted`. Cancel sets `send_status` to `cancelled` if the message is not already sent. The response includes the effectiveness snapshot. Profile update is reported as the flag that was already on the message; this endpoint does not itself update the baseline.

### 10.6 Analysis details panel

A collapsed “Analysis details” block renders `AnalysisResults`: decision, a comparison when the guardrail action is lower than the mathematical band, six bars, PACL, \(E\), \(P_{esc}\), \(R\), baseline, delta, slang, and emoji. Evidence: `AnalysisResults.jsx`.

---

## 11. Database and data design

### 11.1 How the schema is created

Two layers exist, and they are not identical.

1. `database/schema.sql` is what `database/migrate.py --postgres` and `database/init_db.py` apply, including the slang CSV load.
2. SQLAlchemy models in `database.py`, plus models declared in `ril.py`, `rewrite_engine.py`, and `delayed_send.py`, are created with `Base.metadata.create_all`.
3. `ensure_optional_columns` adds missing columns on `messages`, `delayed_send_locks`, `intervention_logs`, and `risk_results` if those tables already exist.

A report schema diagram should follow the **SQLAlchemy models plus `ensure_optional_columns`**, because that is what the running code reads and writes. `schema.sql` is the PostgreSQL bootstrap and is missing columns the application requires. After bootstrap, the application alters and creates the rest.

There is no Alembic history. Primary keys are integer sequences. Foreign keys in both layers use `ON DELETE CASCADE` where the model declares `ondelete="CASCADE"`. Check constraints on the six toxicity scores and the six profile averages are declared on the SQLAlchemy models (`0 ≤ value ≤ 1`). `schema.sql` does not declare those check constraints.

Indexes in `schema.sql`: conversations(user_id), messages(conversation_id), messages(user_id), toxicity_results(message_id), risk_results(message_id), intervention_logs(message_id), unknown_slang(user_id), feedback(message_id), slang_dictionary(slang_term). The SQLAlchemy models do not redeclare these indexes. A database created only by `create_all` may lack them. PostgreSQL initialised from `schema.sql` has them.

`toxicity_results.message_id` and `risk_results.message_id` are not unique. The code often takes the latest row. The ORM relationship on `Message` uses `uselist=False`, which assumes one row. That is a schema/code mismatch to mention carefully: the relationship is one-to-one in the ORM mapping, and the table does not enforce it.

Transactions: analysis stores message, toxicity, and risk in one commit. Send updates message, conversation, intervention log, and profile in one commit. Failures roll back. PostgreSQL uses `SELECT … FOR UPDATE` on the conversation during analysis and on the message during send. SQLite tests skip that lock.

### 11.2 Entity table

| Entity | Purpose | Written by |
| --- | --- | --- |
| `users` | Accounts. Runtime uses one row, username `pause` | `get_local_user` |
| `conversations` | A thread | Pipeline and `POST /api/conversations` |
| `messages` | Draft and delivery state | Pipeline, gateway, cancel |
| `toxicity_results` | Six scores for a message | Pipeline |
| `behavior_profiles` | Running means | Send path |
| `risk_results` | PACL, CEL, \(R\), both decisions | Pipeline |
| `intervention_logs` | What was shown and how the user answered | Pipeline, rewrite store, gateway, response endpoint |
| `slang_dictionary` | 36 glosses used by the slang head | Migration / CSV merge at runtime if the DB is empty of a term |
| `unknown_slang` | Tokens the head’s unknown detector stored | `handle_unknown_slang` |
| `feedback` | Reward rows | `BehavioralLearning` |
| `intervention_effectiveness` | Success and fail counts | `BehavioralLearning` |
| `rewrite_context` | Kept suggestions and validation score | `RewriteEngine.store_rewrite_attempt` |
| `delayed_send_locks` | Active pause | `DelayedSendManager` |

### 11.3 Fields

**users.** `user_id` PK, `username` unique, `email` unique, `password_hash`, `created_at`. The local account sets a password `local-only`, which is hashed with Werkzeug. No endpoint checks that password. `to_dict` removes `password_hash`.

**conversations.** `conversation_id` PK, `user_id` FK, `created_at`, `updated_at`.

**messages.** `message_id` PK, `conversation_id` FK, `user_id` FK, `original_text`, `current_text`, `analyzed_text`, `processed_text` (the enriched model string), `input_type` (`text` or `voice` in the enum; API writes `text`), `transcription_confidence` nullable, `send_status` string, `sent_at`, `analyzed_at`, `profile_updated` boolean, `slang_detections` JSON, `timestamp`.

`send_status` values written by code include `draft`, `approved`, `pending_warning`, `pending_rewrite`, `delayed`, `sent`, `cancelled`. The constant `SEND_STATUSES` in `database.py` lists `draft`, `sending`, `sent`, `blocked` and is not what the pipeline writes. The column is a string, not the decision enum.

**toxicity_results.** `result_id` PK, `message_id` FK, six floats constrained to \([0,1]\).

**behavior_profiles.** `profile_id` PK, `user_id` unique FK, six averages, `message_count`, `updated_at`.

**risk_results.** `risk_id` PK, `message_id` FK, `pacl`, `delta_vector_6d` JSON length 6, `escalation_feature`, `escalation_probability`, `final_risk`, `decision` enum, `previous_vector_6d` JSON, `mathematical_decision`, `guardrail_reason` varchar(64), `model_toxicity` JSON, `trigger_words` JSON, `trigger_category` varchar(64), `timestamp`.

`guardrail_reason` is 64 characters. Combined reasons are concatenated with `+`. A long combination can exceed the column. That is a real schema limit.

**intervention_logs.** `id` PK, `message_id` FK, `action` enum, `suggested_text`, `context_ids` JSON, `user_response` enum (`accepted`, `rejected`, `edited`), `user_action` string, `delay_seconds`, `timestamp`.

**slang_dictionary.** `slang_id` PK, `slang_term`, `meaning`, `category`, `confidence`.

**unknown_slang.** `id` PK, `term`, `sentence`, `user_id` FK, `timestamp`, `review_status` (`pending`, `reviewed`, `approved`, `rejected`). Nothing in the current routes reviews these rows.

**feedback.** `id` PK, `message_id` FK, `intervention` enum, `user_response`, `outcome` (`positive`, `neutral`, `negative`), `reward`, `timestamp`.

**intervention_effectiveness.** `id` PK, `user_id` unique FK, `warn_success`, `warn_fail`, `rewrite_success`, `rewrite_fail`, `delayed_success`, `delayed_fail`, `warn_eff`, `rewrite_eff`, `delayed_send_eff`, `updated_at`. Not in `schema.sql`. Created on first use of `BehavioralLearning`.

**rewrite_context.** `id` PK, `message_id` FK, `original_text`, `suggested_text`, `context_ids` JSON, `validation_score`, `timestamp`. Not in `schema.sql`.

**delayed_send_locks.** `lock_id` PK, `message_id` FK, `conversation_id` FK, `user_id` FK, `original_text`, `final_risk`, `created_at`, `expires_at`, `released_at`, `is_active`. Not in `schema.sql`.

### 11.4 ER diagram

```mermaid
erDiagram
  users ||--o{ conversations : owns
  users ||--o{ messages : writes
  users ||--o| behavior_profiles : has
  users ||--o{ unknown_slang : logs
  users ||--o| intervention_effectiveness : summarizes
  users ||--o{ delayed_send_locks : holds
  conversations ||--o{ messages : contains
  conversations ||--o{ delayed_send_locks : scopes
  messages ||--o{ toxicity_results : scored
  messages ||--o{ risk_results : judged
  messages ||--o{ intervention_logs : shows
  messages ||--o{ feedback : records
  messages ||--o{ rewrite_context : rewrites
  messages ||--o{ delayed_send_locks : locks
```

`slang_dictionary` has no foreign key. It is a global table.

### 11.5 Ownership

Every message, conversation, unknown-slang row, profile, lock, and effectiveness row points at `user_id`. The API checks that id against `g.current_user_id`. Because every request is the same local user, the check passes for that user’s rows and would reject a row with a different id if one were inserted by a test or a script.

---

## 12. API reference

Base path `/api`. JSON. No `Authorization` header is required. CORS allows the configured origins, default `http://localhost:3000`, with credentials support and headers `Content-Type` and `Authorization`. The client does not send a token.

Errors use `{"error": "<code>", "message": "<text>"}`. Analysis model failures become 503 `api_error`. Send refusals become `send_error` with the gateway’s status code.

### 12.1 `GET /api/health`

| Item | Detail |
| --- | --- |
| Auth | None, same local user middleware still runs |
| Success | 200 when slang and toxicity startup checks recorded `inference: actual` |
| Body | `ready`, `production_ready`, torch version, transformers version, CUDA flag, slang report, toxicity report, rewrite catalog report |
| 503 | Models were not verified, or a local model is not `actual` |
| Notes | `production_ready` also requires the Groq model id to appear in the account’s model list. That check is a catalog call, not a rewrite. `FLASK_ENV=testing` skips model verification |

Evidence: `routes.py` `health`, `startup_models.py`.

### 12.2 `POST /api/analyze`

**Body.** `text` or `original_text` (required, non-empty). `input_type` optional, must be `text`. `conversation_id` optional.

**Processing.** Section 4.

**200 body fields that the pipeline always sets:**

`message_id`, `conversation_id`, `original_text`, `context_messages`, `processed_text`, `enriched_text`, `input_type`, `preprocessed`, `slang`, `linguistic_features`, `toxicity`, `model_toxicity`, `safety` (`label`, `quoted`, `negated`, `playful_idiom`), `contextual_threat`, `toxicity_truncated`, `behavioral_baseline`, `profile`, `previous_vector`, `pacl`, `delta_vector`, `delta_vector_6d`, `escalation_feature`, `escalation_probability`, `final_risk`, `risk_score`, `mathematical_decision`, `decision`, `guardrail`, `confidence`, `color_for_ui`, `description`, `action`, `rewrite`, `delayed_send`, `allow_send_original` (always false), `allow_send_anyway` (true only for WARN), `can_send` (true only for ALLOW), `send_status`, `suggested_text`, `warning_message`, `analysis_complete`, `inference`.

**Errors.** 400 empty or non-text. 403 conversation not owned. 404 conversation missing. 503 toxicity, slang, or rewrite service error. 500 storage failure.

`API_DOCUMENTATION.md` shows an example `allow_send_anyway: false` beside a WARN decision, and it says the delay default is 5 seconds. The current code sets `allow_send_anyway` true for WARN and uses 60 seconds. Treat that markdown example as stale. The toxicity numbers in that example are sample JSON, not a measured vector.

### 12.3 `POST /api/send`

**Body.** `message_id` int, `conversation_id` int, `text`, `user_action` default `send`.

**200.** `sent`, ids, `text`, `decision`, `final_risk`, `risk_score`, `pacl`, `escalation_feature`, `escalation_probability`, `send_status`, `user_action`.

**Errors.** Section 9.3. Unexpected exceptions become 500 “Could not send message”.

### 12.4 `GET /api/delayed-send/<message_id>`

Ownership check, then the lock status or the user’s lock status. Response includes `is_locked`, `remaining_seconds`, `expired`, `allow_send_anyway: false`. Missing lock returns `is_locked: false`, `remaining_seconds: 0`.

### 12.5 `GET /api/user/profile`

Returns `user` (no password hash), `profile`, `baseline` as `B_T`, `B_H`, `B_I`, `B_S`, `B_O`, `B_IH` and `vector`, 30-day `intervention_statistics` (`messages_count`, `avg_toxicity`, `escalations_count`, `interventions_count`), `preferences`, and `insights`.

### 12.6 `GET /api/dashboard?days=30`

Counts of analysed and sent messages, average risk, six average toxicity dimensions, decision counts, escalation count, daily toxic trend, message outcome chart data, trigger category counts, last 50 risk rows with a 160-character text preview, insights, slang dictionary size, unknown-term count, and intervention effectiveness. Trigger backfill may call Groq and commit categories.

### 12.7 `POST /api/intervention-response`

**Body.** `message_id`, `user_response` in `cancel|rejected|edit|edited|accepted`, optional `outcome` in `positive|neutral|negative`.

**Effects.** Writes feedback and effectiveness. Cancel sets `send_status = cancelled`. Does not send.

**Errors.** 400 bad body. 404 missing. 403 not owner. 409 already sent. 422 no WARN/REWRITE/DELAYED-SEND risk row.

### 12.8 Conversations

| Method and path | Behaviour |
| --- | --- |
| `POST /api/conversations` | Creates a conversation. 201 |
| `GET /api/conversations` | Lists the local user’s conversations, newest update first |
| `GET /api/conversation/<id>` | Thread with message, latest toxicity, latest risk, and intervention logs. 404 / 403 as usual |

### 12.9 Routes that do not exist

No `/api/auth/*`, no `/api/analyze-voice`, no admin review route for `unknown_slang`, no route that calls `train_escalation_model`. Documents that list those routes describe a different tree.

---

## 13. Frontend

### 13.1 Screens

| Route | Component | What it shows | Backend |
| --- | --- | --- | --- |
| `/` | Redirect to `/chat` | | |
| `/login` | Redirect to `/chat` | No login form | None |
| `/chat` | `Chat.jsx` | Thread of sent messages, unsent draft, warning, rewrite card, delay card, analysis details, emoji picker, text field, Send | analyse, send, conversations, delayed-send status, intervention-response |
| `/dashboard` | `BehaviorDashboard.jsx` | Window selector default 30 days, message and risk summaries, a line chart of daily toxic average (Recharts), intervention follow rates, trigger categories, recent activity | `GET /api/dashboard` |
| `/history` | `MessageHistory.jsx` | Conversation ids and a control that stores the id in `sessionStorage` and opens chat | `GET /api/conversations` |
| `/settings` | `SettingsPage.jsx` | Static title and the sentence “Pause checks a message before it is sent.” No form | None |

Shell: left navigation with Chat, Behavior Dashboard, Message History, Settings, and the subtitle “Think Before You Send”. Evidence: `AppShell.jsx`.

### 13.2 Chat interaction details

- Empty state: “Type a message to analyze it before it is sent.”
- Only messages with `sendStatus === "sent"` are rendered as delivered. Evidence: `messageLifecycle.js`.
- Changing the text after an analysis clears the analysis and returns to idle, except during DELAYED-SEND, where the text can change but the flow stays delayed.
- Emoji insert uses the same change handler.
- “Clear Chat” creates a new conversation. It does not delete the old one.
- If more than one conversation exists, a select list switches threads.
- A pending unsent message can be restored when a thread is loaded (`restorePending`).
- The delay countdown polls `GET /api/delayed-send/<id>` every second.
- There is no chart on the chat screen. The chart is on the dashboard.
- There is no settings control for thresholds.

### 13.3 Components that exist and are easy to mis-describe

| File | Role |
| --- | --- |
| `TextInput.jsx` | A small input with Send and Clear. `Chat.jsx` does not import it. The live composer is inside `Chat.jsx` |
| `InterventionModal.jsx` | WARN / REWRITE / DELAYED-SEND modal. Not imported by the live tree |
| `RiskScore.jsx` | Formats one score. Used by `AnalysisResults.jsx` |
| `EmojiPanel.jsx` | A fixed palette, not the 5,034-row vocabulary. Inserts a character into the draft |

### 13.4 Screenshots to capture manually

No application screenshots were found in the workspace. The PNG files under `documentation/major_project_report/figures/` are report-builder diagrams (architecture, pipeline, bands, data model, risk flow, confusion matrices, pass rates). They are not photographs of the UI. Reuse them only after checking that they still match this dossier.

Capture these from a running build:

| File name to use | Screen | What must be visible |
| --- | --- | --- |
| `ui_chat_empty.png` | `/chat` before typing | Empty hint, composer, emoji button, Send, shell navigation |
| `ui_chat_allow_sent.png` | `/chat` after a clearly mild sentence | The sent bubble only, no warning card |
| `ui_chat_warn.png` | `/chat` on a WARN result | Yellow warning, “Send anyway”, Cancel, unsent banner |
| `ui_chat_rewrite.png` | `/chat` on a REWRITE result | Suggestion card or the unavailable-rewrite error, Use Suggested / Edit / Keep Original, Send disabled |
| `ui_chat_delay.png` | `/chat` during a countdown | Timer, four exercises, unsent text, Send absent or disabled |
| `ui_chat_delay_expired.png` | `/chat` at 00:00 | “The pause is over” and the instruction to edit |
| `ui_analysis_details.png` | Chat with the details panel open | Six scores, PACL, escalation, final risk, mathematical decision if shown |
| `ui_dashboard.png` | `/dashboard` with some history | Counts, line chart, intervention rows, trigger categories |
| `ui_dashboard_empty.png` | `/dashboard` with no messages | Empty or zero state |
| `ui_history.png` | `/history` | Conversation list and the open action |
| `ui_settings.png` | `/settings` | Static Pause card, so the report does not imply a settings form |
| `ui_mobile_chat.png` | `/chat` at a narrow width | Composer and navigation, because the shell changes padding |

Do not invent numbers on top of screenshots. If a screenshot shows scores, those scores are one run of Toxic-BERT, not the illustrative tables in Section 7.

---

## 14. Security, privacy, validation, and safety

### 14.1 Implemented

| Mechanism | Evidence | Limit of the claim |
| --- | --- | --- |
| Single local user, password hash not returned | `local_user.py`, `User.to_dict` | There is no authentication. Anyone who can call the API acts as `pause` |
| Ownership checks on conversation, message, send, delay, intervention, thread | Route handlers and `send_gateway.py` | They matter only if another `user_id` exists |
| CORS origin list | `config.py`, `app.py` | Default is localhost:3000. `SECRET_KEY` defaults to `change-me` |
| PostgreSQL required in non-test startup | `app.py` | Tests may use SQLite memory via `TestingConfig` |
| Parameterised ORM queries | SQLAlchemy usage | Column names in `ALTER TABLE` are fixed strings in `ensure_optional_columns`, not user input |
| Empty text rejected | Analyse and send | No maximum character length before the model. The model truncates at 512 tokens |
| Toxicity and slang failures become 503, not ALLOW | `analyze` exception mapping; `ToxicityAnalysisError` docstring | A failed rewrite on an already decided REWRITE does not allow the original |
| Send cannot bypass a stored REWRITE or DELAYED-SEND | `send_gateway.py` | The client can still edit and submit a new analysis |
| Exact-text match after whitespace normalisation | `send_gateway.py` `_normalize` | Homoglyphs and zero-width characters are not generally stripped on this path. Safety unfolding is only for the regex layer |
| Row locks on PostgreSQL | Pipeline and gateway | Not a substitute for authentication |
| Startup refusal without the two local models and a matching Groq model name | `startup_models.py` | The Groq check is configuration and catalog, not a proof that a later completion will succeed |
| Original text stored as typed | Pipeline sets `original_text=text` | Enriched text is a separate column |

### 14.2 Not implemented, including items older documents mention

- Login, lockout after failed passwords, JWT, refresh tokens, email reset. `SMTP_*` variables are in `.env.example` and `DEPLOYMENT.md`. No mail sender exists in the Python modules.
- Rate limiting.
- CSRF tokens. The API is cookie-less JSON.
- Encryption beyond what PostgreSQL and the host provide. Message text is stored in clear columns.
- A review UI for `unknown_slang`.
- Redaction before the Groq call. Rewrite prompts and topic prompts include the user’s message text and, for rewrite, up to five earlier messages. That is a disclosure to Groq. It should be described as a privacy consequence, not as a secured subprocess.
- Multi-user isolation in the running client.

### 14.3 Safety mechanisms that are real

- Four-way action plus a gateway.
- Threat, severe, and identity score floors that can raise the action without waiting for \(R\).
- A cap that stops a merely toxic, non-threat score from always becoming a delay.
- Quote, negation, and playful-idiom flags that suppress those raises.
- A laughter-emoji lower, blocked when a weapon emoji is present.
- A contextual reader that can lower a threat decision when the object looks harmless or figurative, and that refuses to lower an identity-hate score at or above 0.70.
- Rewrite kept only when a second pass is safer and below 0.55.
- Delay lock that survives the countdown for the original text.
- No silent fallback model.

### 14.4 Failure handling

| Failure | Behaviour |
| --- | --- |
| Toxic-BERT timeout or exception | 503, nothing is treated as a zero vector for that request |
| Slang head missing or bad probability | `SlangModelError`, 503 |
| Groq rewrite failure | Analysis can still return 200 with `rewrite.status = unavailable` if the decision was already REWRITE and the exception is caught in `_rewrite_payload`. Send of the original stays forbidden |
| Groq topic failure | Logged, dashboard still returns, category omitted |
| Database error during analysis | 500 “Could not store analysis”, transaction rolled back |
| RIL failure after a successful send | Logged, the send response still returns. The message is already committed |
| Config import failure inside risk settings | Defaults, including delay fallback of 5 seconds in the decision engine’s own fallback, which differs from the 60-second config |

---

## 15. Technology stack

| Technology | Role in PAUSE | Where |
| --- | --- | --- |
| Python 3.11+ | Backend language. Setup document recommends 3.11 or newer | `backend/` |
| Flask | HTTP application | `app.py`, `api/routes.py` |
| flask-cors | Browser access | `app.py` |
| python-dotenv | Load `.env` | `config.py`, `app.py` |
| Werkzeug | Password hashing for the unused login field; also Flask’s dependency | `database.py` |
| SQLAlchemy | ORM, sessions, `create_all` | `database.py` and satellite models |
| PostgreSQL | Required database | `DATABASE_URL` |
| psycopg2-binary | Driver named in the setup instructions | Setup document, not imported by name in the app modules |
| PyTorch | Model runtime | Toxicity and slang |
| Transformers | Load both Hugging Face models | `toxicity_model.py`, `slang_layer.py` |
| unitary/toxic-bert | Toxicity | Remote checkpoint, cached by Hugging Face |
| xlm-roberta-base | Slang encoder | Remote checkpoint |
| scikit-learn | Slang-head training and the unused escalation trainer; `LogisticRegression` | `train_slang_classifier.py`, `risk_calculation.py` |
| NumPy | Training matrices | Those same modules |
| groq | Rewrite and topic calls | `rewrite_engine.py`, `trigger_category.py`, `startup_models.py` |
| React 18 | UI | `frontend/` |
| React Router 6 | Routes | `App.jsx` |
| Axios | HTTP | `services/api.js` |
| Recharts | Dashboard line chart | `BehaviorDashboard.jsx` |
| Vite 5 | Dev server on port 3000, proxy `/api` to port 5000 | `vite.config.js` |
| Tailwind CSS 3 | Styling | `index.css`, `tailwind.config.js` |
| Node.js 18+ | Frontend toolchain. Setup text recommends Node 20 | `frontend/SETUP.md` |

`requirements.txt` is not in the tree. `backend/SETUP.md` says it is a placeholder and lists the packages to pip-install. There is no committed lock file for Python. `frontend/package-lock.json` is present.

Docker: not in the repository. `DEPLOYMENT.md` shows an uncommitted example using `python:3.11-slim`, gunicorn, `node:20-alpine`, and nginx.

### 15.1 Environment variables

Names only. Do not copy live secrets into the report.

| Variable | Purpose | Default or constraint |
| --- | --- | --- |
| `FLASK_ENV` | Config selection. `testing` skips model checks and Groq topic calls | `production` if unset |
| `FLASK_APP` | Process entry | `app.py` in the example |
| `HOST`, `PORT` | Bind address | `0.0.0.0`, `5000` |
| `SECRET_KEY` | Flask secret | `change-me` if unset |
| `CORS_ORIGINS` | Comma-separated origins | `http://localhost:3000` |
| `DATABASE_URL` | PostgreSQL URI. `postgres://` is rewritten to `postgresql://` | Built from the pieces below if unset |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB` | Pieces of the URI | user `pptis`, host `localhost`, port `5432`, db `pptis` |
| `SLANG_MODEL_NAME` | Must be `xlm-roberta-base` | That name |
| `SLANG_THRESHOLD` | Must be empty or `0.58` | 0.58 |
| `SLANG_CLASSIFIER_PATH` | Optional path to the head | `backend/models/slang_literal_head.pt` |
| `SLANG_CSV_PATH` | Dictionary CSV | `database/slang_dictionary.csv` |
| `GROQ_API_KEY` | Required for startup and rewrite | Empty fails startup |
| `GROQ_MODEL` | Must be `openai/gpt-oss-120b` | That id |
| `LOGISTIC_B`, `LOGISTIC_W_E`, `LOGISTIC_W_P` | Escalation coefficients | 0, 1, 1 |
| `TOXICITY_TIMEOUT_SECONDS`, `TOXICITY_MAX_LENGTH`, `TOXICITY_CACHE_SIZE`, `TOXICITY_BATCH_SIZE` | Toxicity runtime | 30, 512, 256, 8 |
| `ENGLISH_WORDS_PATH` | Word list for unknown-token filtering | `/usr/share/dict/words` |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM`, `SMTP_TLS` | Present in `.env.example` | Not used by the application code |
| `VITE_API_URL` | Axios base URL | `http://localhost:5000` |

The example `.env` contains the password string `pptis` as a local sample. The report should say “a local password in the example file” and should not reproduce connection strings with passwords.

### 15.2 Requirements suitable for the report

**From the project documents, not invented hardware numbers.**

- Software: Python 3.11 or newer, Node.js 18 or newer, PostgreSQL, the pip packages listed in `backend/SETUP.md`, and the npm packages in `frontend/package.json`.
- Network: access to Hugging Face to download the two models on first run, and access to Groq for rewrite and for startup’s model list.
- Disk: the two model checkpoints are large. `DEPLOYMENT.md` recommends a persistent Hugging Face cache. No byte size is stated in code.
- Device: the code uses CUDA when `torch.cuda.is_available()`, otherwise CPU. The stored slang training run records CPU. No minimum RAM or GPU model is specified.

**Suggested specifications, labelled as suggestions, not as measured requirements.** A report may say that a development machine able to load both Transformer checkpoints in CPU memory is the practical floor, and that a GPU is optional because the code detects CUDA. Do not print a gigabyte figure unless you measure the cache on your machine.

---

## 16. Implementation modules for Chapter 6

Write the chapter as a walk through these groups. Each module below states the responsibility the code actually has.

### 16.1 Process and configuration

**`app.py`, `create_app`.** Builds Flask, refuses non-PostgreSQL URIs outside tests, initialises the database, verifies models unless testing or the Werkzeug reloader parent process, registers `/api`, maps `ApiError` and `SendError`, and logs method, path, status, and duration.

**`config.py`, `Config`.** Reads the environment, fixes \(\lambda\), \(\alpha\), thresholds, delay, and \(W\), and exposes the logistic defaults.

**`local_user.py`, `get_local_user`.** The only identity function.

**`startup_models.py`, `verify_primary_models`.** Loads slang, classifies the word “fire” in “The building caught fire.”, loads Toxic-BERT, scores “Thanks for the notes.”, and checks the Groq catalog.

### 16.2 Request orchestration

**`api/routes.py`.**

- `PipelineServices` lazily constructs one instance of each heavy module and caches it on the process.
- `run_analysis_pipeline` is the only composition root for a message.
- Dashboard, profile, conversations, intervention response, and health are separate handlers.
- `_rewrite_payload` isolates Groq failure so a rewrite outage does not become a fake sentence.

Important logic to explain in prose: the pipeline’s choice of `detail["model"]` as \(X_t\); the status map; the fact that profile update is not in this function.

### 16.3 Text front end

**`preprocessing.py`, `Preprocessor`.** Placeholder substitution and tokenisation. `denormalize_for_output` can put URLs back. The pipeline does not call it before storage; it stores original and enriched strings separately.

**`text_normalize.py`, `unfold_for_analysis`.** Leetspeak and a few obfuscations for the regex layer only.

### 16.4 Language features

**`slang_layer.py`.** Dictionary scan, encoder span pooling, softmax head, enrichment, unknown-token storage. This is the module to walk through with the 0.58 rule and the 36-term gloss list.

**`train_slang_classifier.py`.** Offline fit. Explain frozen encoder, logistic head, threshold sweep, and the copy into `nn.Linear`. Say that running the server does not run this script.

**`slang_recognition.py`.** The large CSV. One paragraph is enough: longest match, display only.

**`emoji_recognition.py` and `linguistic_features.py`.** Grapheme clusters, descriptions appended to the model string, laughter flag.

### 16.5 Scoring and policy

**`toxicity_model.py`.** Load, sigmoid, cache, timeout, context window, attribution. Distinguish `inspect` (returns model and merged) from `analyze` (returns merged).

**`safety_patterns.py`.** The label ladder. Be explicit that the live risk vector is the model vector.

**`contextual_threat.py`.** `assess` and the clear/hold contract.

**`risk_calculation.py`.** The formulas in Section 7, in code order: PACL, delta, dot product, sigmoid, mixture, band.

**`decision_engine.py`.** The six-step policy in Section 9. Quote the WARN exception: a WARN band is not promoted to DELAYED-SEND by the regex label alone.

**`behavior_profile.py`.** The running mean and the cache.

### 16.6 Action modules

**`rewrite_engine.py`.** Prompt, Groq call, distinctness check, validation formulas, edit-only fallback, `rewrite_context` insert.

**`delayed_send.py`.** Lock row, remaining-seconds ceiling, exercise list. `attempt_send` exists on the manager; the HTTP send path uses `send_gateway.py`, which re-checks locks itself.

**`send_gateway.py`.** The enforcement table in Section 9.3, then the baseline update.

**`ril.py`.** Reward map, effectiveness, insights, and the unused trainer.

**`trigger_category.py`.** Dashboard-only topics.

### 16.7 Persistence

**`database.py`.** Models, validators, `init_db`, `ensure_optional_columns`. Explain the relationship between this file and `schema.sql`.

**`database/init_db.py` and `migrate.py`.** Postgres bootstrap and optional SQLite creation for scripts. The application process itself will not start on SQLite.

### 16.8 Client

**`api.js`.** Thin wrappers. Timeout 60 seconds, which matters because model inference can be slow.

**`Chat.jsx`.** The state machine `IDLE → ANALYZING → ALLOW | WARNING | REWRITE_REQUIRED | DELAYED_SEND → SENDING → SENT`. This is the right place to describe the user-visible policy.

**`AnalysisResults.jsx`, `BehaviorDashboard.jsx`, `MessageHistory.jsx`, `SettingsPage.jsx`, `AppShell.jsx`.** As in Section 13.

---

## 17. Testing and experimental evidence

### 17.1 What was not done in this extraction

The unit suite was not executed. No new accuracy, latency, or user-study number was produced. Figures below come from files already in the workspace. They should be cited as stored evaluations, with their dates and sample sizes, and they should not be updated by memory.

### 17.2 Automated tests present

Test methods found by name, not a pass/fail run:

| File | `test_` methods | What the file is about |
| --- | --- | --- |
| `test_risk_calculation.py` | 23 | PACL arithmetic, clip, CEL dot product, sigmoid at 0, training-function shape |
| `test_modules.py` | 27 | Local user, preprocess, slang, toxicity, risk, decision thresholds and guardrails, rewrite, delay, database CRUD |
| `test_safety_patterns.py` | 15 | Regex labels and threat regressions |
| `test_contextual_threat.py` | 9 | Harmless versus explicit threat readings |
| `test_linguistic_recognition.py` | 12 | Gen Z and emoji lookup |
| `test_slang_primary_path.py` | 11 | Real encoder and head, including the 0.58 rule |
| `test_preprocessing.py` | 11 | Cleaning |
| `test_message_lifecycle.py` | 12 | Decision bands and send lifecycle, including a printed confusion matrix when that test runs |
| `test_send_policy.py` | 9 | Gateway refusals |
| `test_e2e_application.py` | 8 | Application flows with models; Groq mocked in the ordinary suite |
| `test_integration.py` | 5 | Pipeline integration |
| `test_analysis_context.py` | 6 | Context window behaviour |
| `test_primary_models.py` | 3 | Startup model identity |
| `test_trigger_category.py` | 4 | Topic parser |
| `frontend/src/utils/messageLifecycle.test.js` | small | Sent-message visibility |

Sum of the Python `test_` counts: 155. That is a count of test functions, not a recorded pass count. `docs/SLANG_CLASSIFIER_VALIDATION.md` says “95 backend tests passed” on 1 November 2026. The tree now contains more test functions than 95, so that sentence is a historical run, not a description of the current total.

`package.json` has no `npm test` script. `README.md` says the unit suite runs the real slang and toxicity models, that end-to-end rewrite uses a mocked Groq response, and that `checks/groq_live_check.py` is the live call.

Other checks, not part of `test_*.py`: `checks/groq_live_check.py`, `checks/postgres_integration.py`, `checks/probe_contextual_threat.py`, vocabulary preparation scripts.

### 17.3 Stored slang-head metrics

Source: `backend/models/slang_literal_metrics.json`. Encoder not fine-tuned. Threshold 0.58. These numbers were not recomputed.

**Validation, n = 28 (14 literal, 14 slang).**

| Class | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| Literal | 0.9333 | 1.0000 | 0.9655 | 14 |
| Slang | 1.0000 | 0.9286 | 0.9630 | 14 |

Macro F1 0.9642. Confusion matrix, rows actual, columns predicted literal / slang: literal 14 and 0; slang 1 and 13.

**Test, n = 24 (12 and 12).**

| Class | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| Literal | 0.9167 | 0.9167 | 0.9167 | 12 |
| Slang | 0.9167 | 0.9167 | 0.9167 | 12 |

Macro F1 0.9167. Matrix: literal 11 and 1; slang 1 and 11.

The JSON also stores per-sentence test predictions, including probabilities. Chapter 7 may quote the aggregate table and, if a case discussion is needed, a sentence that is actually in that file. Do not average this test set with the audit.

### 17.4 Stored independent slang audit

Source: `backend/models/slang_independent_audit.json` and `docs/SLANG_CLASSIFIER_VALIDATION.md`, which agree on the headline figures. The audit file has 168 CSV rows. 136 are labelled slang or literal. 32 are unknown or misspelled targets. `trained_on_this_file` is a key in the JSON; the validation document says the head was not retrained and the threshold was not refit on this file. Confirm that key’s boolean in the JSON before writing “held out” in the report; the document states it was not used to pick the threshold.

Primary encoder, uncertain counted as a miss for the true class:

| Class | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| Literal | 0.778 | 0.824 | 0.800 | 51 |
| Slang | 0.956 | 0.765 | 0.850 | 85 |

Macro F1 0.825. The validation document also states accuracy 0.787, accuracy on confident predictions 0.877, and uncertain rate 0.103. Confusion matrix in that document: literal 42 / 3 / 6 and slang 12 / 65 / 8 across predicted literal / slang / uncertain.

Category macro F1 from that document, primary column: Contrast 0.853 (n = 36), Ambiguous 0.866 (n = 16), Sarcasm and humour 0.768 (n = 16), Two senses in one sentence 0.304 (n = 16), Kannada-English 0.980 (n = 16), Hindi-English 0.900 (n = 16), Sentence shape 0.844 (n = 20).

Unknown detection: the document says 29 of 32 intended unknown or misspelled targets were logged. `saltee` and `buss` were in the system word list. `suss` was stemmed to `sus`.

The same document reports an old word-and-character fallback (macro F1 0.441) and says the running application no longer loads that fallback. Do not describe the fallback as a current path. Its numbers explain why it was removed.

Small-n warning for the report: validation 28 and test 24 are small. The audit is larger and still small relative to public toxicity benchmarks. Do not compare these F1 values with a published hate-speech accuracy as if they measured the same task. The slang head does not output ALLOW or WARN.

### 17.5 Stored application evaluation

Source: `docs/PPTIS_Test_Performance_Summary.md`, dated as a live run on 14 November 2026, over 122 sheet cases, with row-level results claimed in `docs/PPTIS_English_Test_Results.xlsx`. This extraction did not open every spreadsheet row and did not re-run the sheet.

| Measure | Stored value |
| --- | --- |
| Executed | 122 |
| Passed | 60 |
| Failed | 62 |
| Pass rate | 49.2% |
| Over-escalation | 27 |
| False negative | 22 |
| False positive | 12 |
| Under-escalation | 1 |

Pass rates by area, as stored: evasion 2/8, sarcasm 2/4, emoji 5/8, Gen Z slang 8/15, identity hostility 4/10, intervention behaviour 4/10, English coverage 5/10, quotation 3/8, threats 6/8, everyday neutral 11/14, direct personal abuse 1/12, context window 9/15.

The same note says rewrite was required on three cases and none returned a rewritten message: two were DELAYED-SEND, so the rewriter was not called, and one was lowered to WARN by a laughter emoji. Delay enforcement held on the cases listed there (I005, I006, R001, R002, R004, R007).

A second stored check in that file: 50 word-recognition sentences, 43 passed, 7 failed (86%).

**How to use this in Chapter 7.** Call it an agreement rate with a project-defined expected action, not an accuracy on a public dataset. State the date. State that this extraction did not repeat it. The current code attributes context and applies the saturated-toxic cap, the playful-emoji lower, and the contextual-threat lower. The 14 November note says six context decisions were wrong because the score did not use the turns, and the existing report draft says the saturated-toxic cap was not what that sheet measured. Those sentences may be historically true and may be outdated relative to today’s code. Do not “correct” the 60/122 figure without a new run. Do not claim the figure still describes every branch that exists now.

`docs/PPTIS_Failure_Investigation_Report.md` is the narrative of that run. Treat recommended code changes in it as historical unless you can see the change in the current file.

### 17.6 Test-case table that can be written without inventing outcomes

For unit tests, “expected” is the assertion. “Actual” is not filled, because this extraction did not run them. Status: **not executed in this extraction**.

| ID | Feature | Scenario encoded in the test | Expected assertion | Actual in this extraction | Evidence |
| --- | --- | --- | --- | --- | --- |
| U-PACL-1 | PACL | 0.6 and baseline 0.4, λ 0.5 | 0.7 | Not run | `test_higher_than_baseline` |
| U-PACL-2 | PACL clip | 0.8 and 0.2 | 1.0 | Not run | `test_clips_high_to_one` |
| U-PACL-3 | PACL clip low | 0.2 and 0.8 | 0.0 | Not run | `test_clips_low_to_zero` |
| U-CEL-1 | Dot product | The 1.28 example | 1.28 | Not run | `test_cel_dot_product` |
| U-SIG-1 | Sigmoid | E = 0, PACL = 0, default weights | 0.5 | Not run | `test_escalation_probability_sigmoid_at_zero` |
| U-BAND-1 | Thresholds | 0.30, 0.55, 0.80 | WARN, REWRITE, DELAYED-SEND | Not run | `test_boundary_thresholds` |
| U-GUARD-1 | Regex versus WARN | risk 0.45 and safety label DELAYED-SEND | stays WARN | Not run | `DecisionEngineTests` around the 0.45 case |
| S-HEAD-1 | Slang head | Stored test split | macro F1 0.9167 on 24 | Stored, not re-run | `slang_literal_metrics.json` |
| S-AUD-1 | Slang audit | 136 labelled rows | macro F1 0.825 | Stored, not re-run | audit JSON and validation note |
| A-122 | Full intervention | 122 sheet rows on 14 Nov 2026 | 60 pass, 62 fail | Stored, not re-run | performance summary |
| A-50 | Word recognition | 50 diagnostic sentences | 43 pass | Stored, not re-run | same summary |

### 17.7 Proposed evaluation plan

Label every item in this subsection as **proposed**. None of it has been done in this extraction.

1. Re-run `python -m unittest discover -s tests -p 'test_*.py'` on the current tree and record pass, fail, skip, and the machine. Separate tests that load the real checkpoints from tests that mock Groq.
2. Re-execute the 122-case sheet. Record `mathematical_decision`, `decision`, `guardrail`, \(R\), and the six scores. That is the only way to know whether the context attribution and the cap changed the 14 November outcomes.
3. Add a timing log around Toxic-BERT and the slang head for a fixed set of lengths. The code logs request duration and does not store a benchmark table.
4. Fit \(b, w_E, w_P\) only if a labelled set of escalating and non-escalating pairs is created, and publish that model’s accuracy separately from the default sigmoid. Until then, describe \(P_{esc}\) as an unfitted logistic.
5. Do not report user satisfaction. There is no study instrument in the repository.
6. If rewrite quality is discussed, score meaning preservation separately. `validate_rewrite` measures risk reduction only. The existing report draft already notes that a refusal sentence can pass `is_safer`.

### 17.8 Existing report figures

These files exist under `documentation/major_project_report/figures/`:

`fig_1_1_message_path.png`, `fig_5_1_architecture.png`, `fig_5_2_pipeline.png`, `fig_5_3_decision_bands.png`, `fig_5_4_data_model.png`, `fig_5_5_risk_flow.png`, `fig_5_6_risk_curve.png`, `fig_6_1_slang_flow.png`, `fig_7_1_validation_cm.png`, `fig_7_2_test_cm.png`, `fig_7_3_audit_cm.png`, `fig_7_4_pass_rates.png`, `fig_7_5_category_f1.png`.

They were produced for an earlier report build. This extraction did not re-render them. The Mermaid diagrams in this dossier are the ones checked against the current code.

---

## 18. Limitations

### 18.1 Verified limitations

- One shared local profile and no authentication.
- Toxicity model is an off-the-shelf English multi-label checkpoint. The project does not fine-tune it.
- Slang evaluation sets are small: 24 test sentences and 136 audited labelled sentences. Two-sense sentences are the weak stored category (macro F1 0.304, n = 16).
- The gloss dictionary used to enrich text has 36 entries. The 266,473-row Gen Z table does not change the toxicity string.
- Escalation coefficients are unfitted defaults. \(P_{esc} \ge 0.5\) whenever \(E \ge 0\). A message that matches a 0.5 toxic baseline with \(E = 0\) falls in REWRITE.
- Personalisation uses only the toxic average, and only of messages that were sent.
- Guardrails are hand-written patterns. They miss paraphrases that the patterns do not list, and they can fire on wording that resembles a listed phrase. The 14 November sheet’s 22 false negatives and 27 over-escalations are the stored evidence of that kind of error, subject to the date caveat.
- Direct personal abuse passed 1 of 12 cases in that stored sheet.
- Rewrite can fail closed. A suggestion that is safer but still at or above 0.55 is discarded. A suggestion that lowers risk by refusing the intent can still pass, because meaning is not scored.
- Context is at most five messages and 512 tokens.
- Unknown-token detection depends on the operating-system word list and a crude stemmer.
- `guardrail_reason` is only 64 characters.
- Profile cache and model cache are per process. More than one Gunicorn worker means more than one copy of the models and a possible stale profile cache.
- Dashboard topic labels send message text to Groq.
- Settings does not configure the system.
- `schema.sql` lags the ORM. A database that was never started after the SQL file was applied will lack columns until `ensure_optional_columns` and `create_all` run.
- Voice and login remain in comments, enums, Vite’s proxy, and old audits, which will confuse a reader who trusts those files.

### 18.2 Potential limitations that need a new measurement

- Whether today’s context attribution changes the 9/15 context result.
- Whether the saturated-toxic cap reduces false delays on insults about objects, and whether it lets a serious message through.
- Latency and memory of loading both Transformers.
- Behaviour of the unknown-token list on a machine without `/usr/share/dict/words`.
- Rate and content of Groq refusals in rewrite.
- Whether `uselist=False` hides extra toxicity rows if a message is ever scored twice.

### 18.3 Claims the report should not make

- Do not state a user-satisfaction score, a deployment user count, or a percentage reduction in harm.
- Do not state that the escalation model was trained in “Phase 6” as a completed experiment. The comment in `risk_calculation.py` says the coefficients are trained. The workspace does not contain the fitted file, and the route does not train them.
- Do not state that RIL updates the policy. It updates counters.
- Do not state that the system is privacy-preserving or robust against evasion. Leetspeak unfolding is a short map, and the stored evasion pass rate was 2/8.
- Do not state multilingual toxicity coverage. A high F1 on 16 Hindi-English or Kannada-English slang sentences is a slang-sense result on that slice.
- Do not describe JWT, Whisper, or voice analysis as features of this tree.
- Do not present the illustrative \(R\) values in Section 7 as model outputs.
- Do not compare 49.2% with a paper’s classification accuracy. One is agreement with an intervention sheet. The other is a different task.

---

## 19. Diagrams for the report

Each diagram below matches the current implementation. Suggested chapter placement is in Section 20.

### 19.1 System architecture

**Title:** PAUSE runtime architecture.  
**Purpose:** Show the browser, the API, the local models, Groq, and PostgreSQL.  
**Place:** Chapter 5.  
**Diagram:** Section 3.1.  
**Explanation:** Analysis and enforcement are inside Flask. The browser does not score text. Groq is outside the risk formula.

### 19.2 Message workflow

**Title:** From Send to delivery or intervention.  
**Purpose:** The path a draft takes.  
**Place:** Chapter 5, and a short reminder in Chapter 6.  
**Diagram:** Section 4.2.  
**Explanation:** ALLOW and confirmed WARN call `/api/send`. REWRITE and DELAYED-SEND return to analysis only after the text changes.

### 19.3 Risk calculation

**Title:** Dependencies among \(X_t\), PACL, \(E\), \(P_{esc}\), and \(R\).  
**Purpose:** Keep the formula chapter aligned with the code.  
**Place:** Chapter 5.  
**Diagram:** Section 7.1.  
**Explanation:** Guardrails sit after \(R\). They are not terms inside \(R\).

### 19.4 Decision policy

**Title:** Action selection after the mathematical band.

```mermaid
flowchart TD
  R["R"] --> B{"Band"}
  B -->|"R < 0.30"| A["ALLOW"]
  B -->|"R < 0.55"| W["WARN"]
  B -->|"R < 0.80"| RW["REWRITE"]
  B -->|else| D["DELAYED-SEND"]
  D --> CAP{"Toxic high and threat, severe, identity below their floors?"}
  CAP -->|yes, object| A
  CAP -->|yes, self| W
  CAP -->|yes, otherwise| RW
  CAP -->|no| G
  A --> G["Threat / severe / identity guardrail may raise"]
  W --> G
  RW --> G
  G --> LAB["Regex label may raise, except WARN stays WARN against a delay label"]
  LAB --> EM{"Laughter emoji and no weapon emoji?"}
  EM -->|yes and above WARN| W2["WARN"]
  EM -->|no| CT
  W2 --> CT{"Contextual effect clear and identity under 0.70?"}
  CT -->|yes| FLOOR["Lower to floor"]
  CT -->|no| OUT["Final action, R unchanged"]
  FLOOR --> OUT
```

**Place:** Chapter 5.  
**Explanation:** Read this top to bottom. It is the order in `make_decision`, including the branch that only the delay band enters.

### 19.5 Send enforcement

```mermaid
flowchart TD
  S["POST /api/send"] --> OWN{"Owns message and conversation?"}
  OWN -->|no| ERR["403 or 404"]
  OWN -->|yes| TXT{"Text matches analysed text?"}
  TXT -->|no| E2["409 re-analyse"]
  TXT -->|yes| LOCK{"Delay lock still running?"}
  LOCK -->|yes| E3["403 wait"]
  LOCK -->|no| DEC{"Stored decision"}
  DEC -->|ALLOW| OK["Mark sent, update baseline"]
  DEC -->|WARN and send_anyway| OK
  DEC -->|WARN otherwise| E4["409"]
  DEC -->|REWRITE or DELAYED-SEND| E5["403 original blocked"]
```

**Place:** Chapter 5 or 6.  
**Explanation:** The decision used here is the database value, not a field from the browser.

### 19.6 Sequence of a rewrite

```mermaid
sequenceDiagram
  actor User
  participant UI as Chat.jsx
  participant API as routes.py
  participant Tox as Toxic-BERT
  participant Risk as RiskCalculator
  participant Groq
  User->>UI: Send
  UI->>API: POST /api/analyze
  API->>Tox: score enriched text
  Tox-->>API: six scores
  API->>Risk: PACL, E, P_esc, R
  Risk-->>API: R in REWRITE
  API->>Groq: rewrite prompt
  Groq-->>API: candidate
  API->>Tox: score candidate
  API->>Risk: validation R
  API-->>UI: suggestion or edit-only
  Note over UI,API: Original POST /api/send is rejected
```

**Place:** Chapter 6.  
**Explanation:** The second Toxic-BERT call is the safety check on the suggestion. It uses the validation baseline of Section 6.12.

### 19.7 Data model

**Title:** Persistent entities.  
**Diagram:** Section 11.4.  
**Place:** Chapter 5.  
**Explanation:** Mention that three tables are created by the application rather than by `schema.sql`.

---

## 20. Mapping onto the college chapter list

The chapter list below is the one in the request and the one used by the existing report builder (`content_part1.py` describes Chapters 1–8 plus references). A separate college format PDF was not readable as an additional template in this extraction. `documentation/major_project_report/Report_Quality_Check.md` is in the tree but could not be opened here. Do not invent a fixed subsection numbering. Place the material as follows.

### Chapter 1 — Introduction

- Section 2.1 and 2.2, shortened.
- Problem, users, and the four actions.
- What the system refuses to do (no login, no voice, no unenforced label), in a few sentences, so the scope is honest.
- A pointer to the 122-case agreement rate and the slang audit as the measurements the later chapter will use, without turning the introduction into a results section.
- Figure: message path (Section 4.2 or the existing `fig_1_1` if it still matches).

The long literature motivation should stay light. The code does not contain a literature argument.

### Chapter 2 — Literature survey

This dossier does not verify papers. Write the survey from the papers. The existing builder files under `documentation/major_project_report/build/` contain a draft survey. Any sentence in that draft that describes PAUSE’s behaviour should be checked against Sections 5–10 before it is kept. Do not import a paper’s accuracy into a PAUSE results table.

### Chapter 3 — Analysis of reviewed papers

Use the papers to name gaps, then use this dossier to say which gap the implementation actually addresses:

- A label is not a send policy: Chapter 3 can point forward to the gateway.
- Context: the implementation has a five-message attribution rule, not a thread model from a paper.
- Obfuscation: a small unfold map, and a stored evasion result of 2/8.
- Slang and emoji: a linear head plus lookups, with the audit’s two-sense weakness.
- Personalisation: a running mean, not a user embedding.
- Generation: rewrite is risk-checked and easy to confuse with a detoxification paper. Section 6.12 is the distinction.

Keep published numbers in the paper column and PAUSE numbers in the project column.

### Chapter 4 — Requirement analysis

Derive requirements from behaviour that exists, and mark anything else as out of scope.

**Functional, because the code does them.**

- The system shall score a typed draft into six toxicity dimensions.
- The system shall compute PACL, an escalation feature, an escalation probability, and a final risk with the fixed constants in Section 6.
- The system shall map risk to four actions and then apply the guardrails in Section 9.
- The system shall refuse to send a REWRITE or DELAYED-SEND original.
- The system shall allow WARN only with an explicit confirmation.
- The system shall re-score a rewrite suggestion and discard it when it is not safer or not below 0.55.
- The system shall hold a delayed message for 60 seconds and still require an edited re-analysis.
- The system shall keep a toxic running mean of sent messages.
- The system shall record intervention responses and show them on a dashboard.
- The system shall load the specified local models at startup and fail if they do not load.

**Non-functional, as implemented rather than as a wish.**

- PostgreSQL is required for a normal start.
- One local profile, no login.
- Inference on CPU or CUDA.
- Groq is required for rewrite and is a third-party dependency.
- Failures of the toxicity model do not become ALLOW.

**Interface.**

- Browser UI on the four routes.
- JSON API in Section 12.
- Out of scope: voice, account screens, a settings form that changes thresholds.

**Data requirements.**

- The entities in Section 11.
- External data: Toxic-BERT, XLM-RoBERTa, Groq, the three CSV files.

Hardware: Section 15.2. Separate “stated in setup documents” from “suggested”.

### Chapter 5 — System design and analysis

This is the design chapter. Use:

- Section 3 architecture and the component table.
- Section 4 workflow.
- Section 7 formulas, the dependency diagram, and the illustrative calculations, clearly marked illustrative.
- Section 9 decision table and flowchart.
- Section 11 ER diagram.
- Section 8, so personalisation is designed as a running mean and not drawn as a learning loop that updates weights.

Stand-alone deployment is the React build plus Flask plus PostgreSQL. An integrated deployment is another client calling the same API. Both are supported by the API. Only the React client is in the repository.

Do not put experimental pass rates here except as a forward reference.

### Chapter 6 — Implementation

Walk the modules in Section 16 in pipeline order: request, preprocess, slang, emoji, toxicity, risk, decision, rewrite, delay, gateway, profile, feedback, screens. Include:

- The exact code path that chooses `detail["model"]`.
- The slang head’s softmax and 0.58 rule.
- The send gateway’s refusal list.
- Snippets or line citations from `risk_calculation.py` and `decision_engine.py` rather than rewritten formulas.
- A short note on `schema.sql` versus `ensure_optional_columns`.

Avoid listing filenames without saying what the function returns.

### Chapter 7 — Experimental results

Use only Section 17.

- Slang validation and test tables, with n = 28 and n = 24.
- Independent audit, with n = 136 labelled and n = 32 unknown, plus the category table and the two-sense result.
- The 122-case sheet as an agreement evaluation dated 14 November 2026, with the area table and the failure types.
- The 50-sentence word-recognition note.
- An explicit statement of what was not measured: end-to-end latency, the current sheet after later policy changes, user satisfaction, and a fitted escalation model.
- Error analysis can use the stored failure types. Do not add new root causes that the sheet does not support, unless you re-run it.
- The proposed plan in Section 17.7 can appear as “further measurement required”, not as results.

If the college expects the chapter to reflect the final code, the honest paragraph is: the stored sheet is the available full-system evidence; the decision function has branches the sheet write-up says were not the thing being measured; a repeat run is future work listed in Chapter 8.

### Chapter 8 — Conclusion and future scope

Conclusion, matched to evidence:

- PAUSE implements a pre-send check with four enforced actions, a six-dimensional toxicity model, a small trained slang head, and a fixed personalisation formula.
- The slang head is usable on its small audit and weak when one sentence contains two senses.
- The full intervention matched the project sheet on 60 of 122 cases in the stored run.
- Personalisation and “RIL” are baseline updates and feedback ratios. They are not online training.
- The escalation probability used in operation is the default logistic.

Future scope that the limitations justify:

- Repeat the 122-case sheet on the current guardrails and publish mathematical decision and guardrail reason.
- Fit the escalation logistic only with a real labelled set, and keep \(\lambda\) and \(\alpha\) fixed if the design still wants them fixed.
- Replace or precede the identity and threat lists with a paraphrase set, because the stored false negatives are the evidence that lists miss wording.
- Decide whether unsent messages should enter the baseline. Today they do not.
- Add authentication if more than one person will use a deployment.
- Measure rewrite meaning separately from risk.
- Remove or clearly mark stale voice and login documents so the report and the code tell the same story.

### References

Use the project’s `documentation/major_project_report/References_and_Citations.md` and the papers you actually read. This dossier is not a reference list. Cite software as software: Hugging Face model cards for `unitary/toxic-bert` and `xlm-roberta-base`, the Groq model id, Flask, PyTorch, and scikit-learn. Do not invent bibliographic details.

### Material that is still missing for an examiner

- A fresh test-suite log.
- A fresh 122-case run, if Chapter 7 is supposed to describe the final decision function.
- UI screenshots from Section 13.4.
- A measured model-download size and a latency table, if the college requires performance numbers.
- Literature text written from the papers, not from this file.

---

## 21. Documents that disagree with the current code

| Document | What it says that the current tree does not support |
| --- | --- |
| `pptis-plus-plus/NEW_VERSION_COMPLETE_TECHNICAL_AUDIT.md` | `modules/auth.py`, JWT, `speech_to_text.py`, `VoiceInput.jsx`, `POST /api/analyze-voice`. Those files are not in the tree. The audit’s note that escalation defaults are 0, 1, 1 and that training is not on the request path **does** match the current code. |
| `pptis-plus-plus/docs/PPTIS_PLUSPLUS_E2E_AUDIT_REPORT.md` | Voice route and logout. |
| `pptis-plus-plus/frontend/SETUP.md` | Login and register screens. `App.jsx` redirects `/login` to `/chat`. |
| `pptis-plus-plus/API_DOCUMENTATION.md` | Example WARN payload sets `allow_send_anyway` false; current pipeline sets it true for WARN. The document says the delay default is 5 seconds; `Config.DELAYED_SEND_DURATION` is 60. The example toxicity numbers are illustrative. |
| `pptis-plus-plus/DEPLOYMENT.md` | SMTP password reset and login lockout after 5 failures. The scaling and “do not tune \(\lambda\) or \(\alpha\)” remarks match the code. The remark that \(b, w_E, w_P\) change after RIL retraining is true only if something calls the trainer. Nothing in the routes does. |
| `frontend/vite.config.js` | Proxies `/auth` to Flask. No auth blueprint is registered. |
| `database/schema.sql` | Voice enum, and a slimmer set of columns than the models. |
| `risk_calculation.py` module docstring | Says \(b, w_E, w_P\) “are TRAINED (Phase 6), not fixed.” The functions exist. The shipped values are the defaults, and no Phase 6 artefact file is present. Describe the docstring as an intention that is not what the running defaults do. |
| `backend/api/schemas.py` | Empty file. |

Prefer the Python and JSX cited in this dossier over those documents when they conflict.

---

## 22. File index for a writer who needs to check a claim

| Question | Open this first |
| --- | --- |
| Formula for PACL, CEL, \(P_{esc}\), \(R\) | `pptis-plus-plus/backend/modules/risk_calculation.py` |
| Constants | `pptis-plus-plus/backend/config.py` |
| Pipeline order and the model-vector choice | `pptis-plus-plus/backend/api/routes.py` `run_analysis_pipeline` |
| Guardrail order | `pptis-plus-plus/backend/modules/decision_engine.py` `make_decision` |
| Send refusal | `pptis-plus-plus/backend/modules/send_gateway.py` `send_analyzed_message` |
| Baseline update | `pptis-plus-plus/backend/modules/behavior_profile.py` `apply_vector` |
| Toxicity and context | `pptis-plus-plus/backend/modules/toxicity_model.py` |
| Slang head | `pptis-plus-plus/backend/modules/slang_layer.py` and `train_slang_classifier.py` |
| Rewrite check | `pptis-plus-plus/backend/modules/rewrite_engine.py` `validate_rewrite` |
| Feedback | `pptis-plus-plus/backend/modules/ril.py` |
| Tables | `pptis-plus-plus/backend/modules/database.py` |
| Bootstrap SQL | `pptis-plus-plus/database/schema.sql` |
| Screens | `pptis-plus-plus/frontend/src/components/Chat.jsx` |
| Stored slang numbers | `pptis-plus-plus/backend/models/slang_literal_metrics.json`, `slang_independent_audit.json` |
| Stored system test | `pptis-plus-plus/docs/PPTIS_Test_Performance_Summary.md` |

---

## 23. Extraction limits

- Line numbers can drift if the files are edited after 29 November 2026. The function names are the stable handles.
- CSV row counts were taken by reading the files in this workspace: slang dictionary 36, Gen Z vocabulary 266,473, emoji vocabulary 5,034, slang labels 148, audit CSV 168, contextual-threat fixture 39.
- Model weights were not re-loaded. Startup behaviour is taken from `startup_models.py` and the slang loader.
- The college format file could not be opened as a separate template. Chapter placement follows the eight-chapter list in the request and in the existing report builder.
- This file is safe to upload as source material. It does not contain a live `GROQ_API_KEY`. It names the sample database password only as a class of secret to keep out of the report.
