"""Database dictionary and a labelled numerical illustration of the risk equations."""


def last_extra():
    b = []
    A = b.append
    A(("h2", "6.18 Database Dictionary"))
    A(("p", "The schema file is the contract for the PostgreSQL types. The ORM adds columns the pipeline writes. This section is a dictionary of those tables so that a reader can reconstruct one decision from the rows without opening every module. Names are the names in the source. No sample row from a live database is invented."))
    A(("p", "The relational schema is user-oriented. users stores user_id, a unique username, a unique email, a password hash and a creation time, and conversations, messages and behaviour profiles refer to that user identifier. The running application does not implement registration, authentication or independent multi-user sessions. It uses one configured local profile, the username pause. The password hash is part of the table because the original schema included an account. The current interface does not ask for it. conversations stores conversation_id, the owning user_id, and created and updated times. Deleting a user cascades to that user’s conversations. messages stores the original text, the processed text, the input type, an optional transcription confidence that the text pipeline does not fill, and the timestamp. The ORM also stores current_text, analyzed_text, send_status, sent_at, analyzed_at, profile_updated and slang_detections. send_status is the state the gateway reads. analyzed_text is the string it compares."))
    A(("p", "toxicity_results stores the six scores for one message, each as a double-precision value, with a foreign key that cascades on delete. risk_results stores PACL, the six-dimensional delta as JSON, the escalation feature, the escalation probability, the final risk, the decision enum, optional trigger words and a trigger category. The ORM also stores the previous vector, the mathematical decision, the guardrail reason and the model toxicity object. Those extra columns are what make Table 7.5 discussable from the database rather than only from a log line. If a future sheet is stored, the guardrail reason is the column that shows whether a cap moved the action."))
    A(("p", "behavior_profiles stores one row per user: six running averages, a message count and an updated time. The count is the number of vectors folded in, which the send path increments only on a successful send. intervention_logs stores the action, an optional suggestion, context identifiers, an optional user response, an optional user action, an optional delay in seconds and a timestamp. rewrite_context, created by the rewrite module, stores the original text, the suggestion, context identifiers and a validation score. delayed_send_locks stores the message, the conversation, the user, the original text, the final risk, the creation time, the expiry, an optional release time and an active flag. intervention_effectiveness stores one row per user with success and failure counters and three ratios. unknown_slang stores a term, the sentence, the user, a timestamp and a review status that defaults to pending. feedback stores the intervention, the response, the outcome and the reward. slang_dictionary stores the term, the meaning, a category and a confidence."))
    A(("caption", "Table 6.3  Tables a single analysis and a later send can touch."))
    A(("table",
       ["Table", "Written by", "Read by"],
       [
           ["messages", "Analyse, then send", "Context window, gateway, history"],
           ["toxicity_results", "Analyse", "CEL, profile update, history"],
           ["risk_results", "Analyse", "Gateway, dashboard, history"],
           ["intervention_logs", "Analyse and send", "Profile statistics"],
           ["behavior_profiles", "Send", "Next PACL"],
           ["delayed_send_locks", "DELAYED-SEND", "Gateway and status route"],
           ["rewrite_context", "Approved rewrite", "Audit of a suggestion"],
           ["unknown_slang", "Unknown-token scan", "Review queue, not the decision"],
           ["slang_dictionary", "Migration and CSV merge", "Candidate detection"],
       ]))
    A(("p", "Table 6.4 is the column structure of those tables. A type taken from the schema file is the PostgreSQL type written there. A column marked ORM is not in that file. The SQLAlchemy models declare it. rewrite_context, delayed_send_locks and intervention_effectiveness are created by their modules. Their integer primary keys are the keys the models generate. JSONB appears only where the schema file writes JSONB. The models declare delta_vector_6d, trigger_words and context_ids as JSON rather than JSONB. An ORM-only document column is also JSON. sent_at and analyzed_at are timezone-aware in the message model, so Table 6.4 records them as TIMESTAMPTZ. If the optional-column helper adds those two columns to a database built from the schema file, it adds them as TIMESTAMP without time zone. The same helper adds send_status and profile_updated with their defaults, but without the NOT NULL constraint declared by the model. The models check that each toxicity score, each behaviour average, and a present transcription confidence lie between 0 and 1, and that message_count is not negative. The schema file does not declare those checks. Table 6.5 lists the five enumerated types. Their names and values match the schema file and the model enumerations. send_status is a string with a default of draft. It is not one of those enumerated types."))
    A(("caption", "Table 6.4  Column structure of the PAUSE database. ORM marks a column that schema.sql does not declare."))
    A(("table",
       ["Table", "Column", "Type", "Constraint"],
       [
           ["users", "user_id", "SERIAL", "Primary key"],
           ["users", "username", "VARCHAR(150)", "NOT NULL, unique"],
           ["users", "email", "VARCHAR(255)", "NOT NULL, unique"],
           ["users", "password_hash", "VARCHAR(255)", "NOT NULL"],
           ["users", "created_at", "TIMESTAMPTZ", "NOT NULL, default now"],
           ["conversations", "conversation_id", "SERIAL", "Primary key"],
           ["conversations", "user_id", "INTEGER", "NOT NULL, references users, cascade"],
           ["conversations", "created_at", "TIMESTAMPTZ", "NOT NULL, default now"],
           ["conversations", "updated_at", "TIMESTAMPTZ", "NOT NULL, default now"],
           ["messages", "message_id", "SERIAL", "Primary key"],
           ["messages", "conversation_id", "INTEGER", "NOT NULL, references conversations, cascade"],
           ["messages", "user_id", "INTEGER", "NOT NULL, references users, cascade"],
           ["messages", "original_text", "TEXT", "NOT NULL"],
           ["messages", "processed_text", "TEXT", "Nullable"],
           ["messages", "input_type", "input_type_enum", "NOT NULL"],
           ["messages", "transcription_confidence", "DOUBLE PRECISION", "Nullable"],
           ["messages", "timestamp", "TIMESTAMPTZ", "NOT NULL, default now"],
           ["messages", "current_text", "TEXT", "Nullable, ORM"],
           ["messages", "analyzed_text", "TEXT", "Nullable, ORM"],
           ["messages", "send_status", "VARCHAR(32)", "NOT NULL, default draft, ORM"],
           ["messages", "sent_at", "TIMESTAMPTZ", "Nullable, ORM"],
           ["messages", "analyzed_at", "TIMESTAMPTZ", "Nullable, ORM"],
           ["messages", "profile_updated", "BOOLEAN", "NOT NULL, default false, ORM"],
           ["messages", "slang_detections", "JSON", "Nullable, ORM"],
           ["toxicity_results", "result_id", "SERIAL", "Primary key"],
           ["toxicity_results", "message_id", "INTEGER", "NOT NULL, references messages, cascade"],
           ["toxicity_results", "toxic", "DOUBLE PRECISION", "NOT NULL"],
           ["toxicity_results", "threat", "DOUBLE PRECISION", "NOT NULL"],
           ["toxicity_results", "insult", "DOUBLE PRECISION", "NOT NULL"],
           ["toxicity_results", "severe_toxic", "DOUBLE PRECISION", "NOT NULL"],
           ["toxicity_results", "obscene", "DOUBLE PRECISION", "NOT NULL"],
           ["toxicity_results", "identity_hate", "DOUBLE PRECISION", "NOT NULL"],
           ["behavior_profiles", "profile_id", "SERIAL", "Primary key"],
           ["behavior_profiles", "user_id", "INTEGER", "NOT NULL, unique, references users, cascade"],
           ["behavior_profiles", "avg_toxic", "DOUBLE PRECISION", "NOT NULL, default 0"],
           ["behavior_profiles", "avg_threat", "DOUBLE PRECISION", "NOT NULL, default 0"],
           ["behavior_profiles", "avg_insult", "DOUBLE PRECISION", "NOT NULL, default 0"],
           ["behavior_profiles", "avg_severe_toxic", "DOUBLE PRECISION", "NOT NULL, default 0"],
           ["behavior_profiles", "avg_obscene", "DOUBLE PRECISION", "NOT NULL, default 0"],
           ["behavior_profiles", "avg_identity_hate", "DOUBLE PRECISION", "NOT NULL, default 0"],
           ["behavior_profiles", "message_count", "INTEGER", "NOT NULL, default 0"],
           ["behavior_profiles", "updated_at", "TIMESTAMPTZ", "NOT NULL, default now"],
           ["risk_results", "risk_id", "SERIAL", "Primary key"],
           ["risk_results", "message_id", "INTEGER", "NOT NULL, references messages, cascade"],
           ["risk_results", "pacl", "DOUBLE PRECISION", "NOT NULL"],
           ["risk_results", "delta_vector_6d", "JSONB", "NOT NULL"],
           ["risk_results", "escalation_feature", "DOUBLE PRECISION", "NOT NULL"],
           ["risk_results", "escalation_probability", "DOUBLE PRECISION", "NOT NULL"],
           ["risk_results", "final_risk", "DOUBLE PRECISION", "NOT NULL"],
           ["risk_results", "decision", "decision_action_enum", "NOT NULL"],
           ["risk_results", "trigger_words", "JSONB", "Nullable"],
           ["risk_results", "trigger_category", "VARCHAR(64)", "Nullable"],
           ["risk_results", "timestamp", "TIMESTAMPTZ", "NOT NULL, default now"],
           ["risk_results", "previous_vector_6d", "JSON", "Nullable, ORM"],
           ["risk_results", "mathematical_decision", "VARCHAR(32)", "Nullable, ORM"],
           ["risk_results", "guardrail_reason", "VARCHAR(64)", "Nullable, ORM"],
           ["risk_results", "model_toxicity", "JSON", "Nullable, ORM"],
           ["intervention_logs", "id", "SERIAL", "Primary key"],
           ["intervention_logs", "message_id", "INTEGER", "NOT NULL, references messages, cascade"],
           ["intervention_logs", "action", "decision_action_enum", "NOT NULL"],
           ["intervention_logs", "suggested_text", "TEXT", "Nullable"],
           ["intervention_logs", "context_ids", "JSONB", "Nullable"],
           ["intervention_logs", "user_response", "user_response_enum", "Nullable"],
           ["intervention_logs", "delay_seconds", "INTEGER", "Nullable"],
           ["intervention_logs", "timestamp", "TIMESTAMPTZ", "NOT NULL, default now"],
           ["intervention_logs", "user_action", "VARCHAR(64)", "Nullable, ORM"],
           ["slang_dictionary", "slang_id", "SERIAL", "Primary key"],
           ["slang_dictionary", "slang_term", "VARCHAR(255)", "NOT NULL"],
           ["slang_dictionary", "meaning", "TEXT", "NOT NULL"],
           ["slang_dictionary", "category", "VARCHAR(50)", "Nullable"],
           ["slang_dictionary", "confidence", "DOUBLE PRECISION", "Nullable"],
           ["unknown_slang", "id", "SERIAL", "Primary key"],
           ["unknown_slang", "term", "VARCHAR(255)", "NOT NULL"],
           ["unknown_slang", "sentence", "TEXT", "NOT NULL"],
           ["unknown_slang", "user_id", "INTEGER", "NOT NULL, references users, cascade"],
           ["unknown_slang", "timestamp", "TIMESTAMPTZ", "NOT NULL, default now"],
           ["unknown_slang", "review_status", "review_status_enum", "NOT NULL, default pending"],
           ["feedback", "id", "SERIAL", "Primary key"],
           ["feedback", "message_id", "INTEGER", "NOT NULL, references messages, cascade"],
           ["feedback", "intervention", "decision_action_enum", "NOT NULL"],
           ["feedback", "user_response", "user_response_enum", "Nullable"],
           ["feedback", "outcome", "outcome_enum", "Nullable"],
           ["feedback", "reward", "DOUBLE PRECISION", "Nullable"],
           ["feedback", "timestamp", "TIMESTAMPTZ", "NOT NULL, default now"],
           ["rewrite_context", "id", "INTEGER", "Primary key, ORM"],
           ["rewrite_context", "message_id", "INTEGER", "NOT NULL, references messages, cascade, ORM"],
           ["rewrite_context", "original_text", "TEXT", "NOT NULL, ORM"],
           ["rewrite_context", "suggested_text", "TEXT", "NOT NULL, ORM"],
           ["rewrite_context", "context_ids", "JSON", "Nullable, ORM"],
           ["rewrite_context", "validation_score", "FLOAT", "Nullable, ORM"],
           ["rewrite_context", "timestamp", "TIMESTAMPTZ", "NOT NULL, default now, ORM"],
           ["delayed_send_locks", "lock_id", "INTEGER", "Primary key, ORM"],
           ["delayed_send_locks", "message_id", "INTEGER", "NOT NULL, references messages, cascade, ORM"],
           ["delayed_send_locks", "conversation_id", "INTEGER", "Nullable, references conversations, cascade, ORM"],
           ["delayed_send_locks", "user_id", "INTEGER", "NOT NULL, references users, cascade, ORM"],
           ["delayed_send_locks", "original_text", "TEXT", "NOT NULL, ORM"],
           ["delayed_send_locks", "final_risk", "FLOAT", "NOT NULL, ORM"],
           ["delayed_send_locks", "created_at", "TIMESTAMPTZ", "NOT NULL, default now, ORM"],
           ["delayed_send_locks", "expires_at", "TIMESTAMPTZ", "NOT NULL, ORM"],
           ["delayed_send_locks", "released_at", "TIMESTAMPTZ", "Nullable, ORM"],
           ["delayed_send_locks", "is_active", "BOOLEAN", "NOT NULL, default true, ORM"],
           ["intervention_effectiveness", "id", "INTEGER", "Primary key, ORM"],
           ["intervention_effectiveness", "user_id", "INTEGER", "NOT NULL, unique, references users, cascade, ORM"],
           ["intervention_effectiveness", "warn_success", "INTEGER", "NOT NULL, default 0, ORM"],
           ["intervention_effectiveness", "warn_fail", "INTEGER", "NOT NULL, default 0, ORM"],
           ["intervention_effectiveness", "rewrite_success", "INTEGER", "NOT NULL, default 0, ORM"],
           ["intervention_effectiveness", "rewrite_fail", "INTEGER", "NOT NULL, default 0, ORM"],
           ["intervention_effectiveness", "delayed_success", "INTEGER", "NOT NULL, default 0, ORM"],
           ["intervention_effectiveness", "delayed_fail", "INTEGER", "NOT NULL, default 0, ORM"],
           ["intervention_effectiveness", "warn_eff", "FLOAT", "NOT NULL, default 0, ORM"],
           ["intervention_effectiveness", "rewrite_eff", "FLOAT", "NOT NULL, default 0, ORM"],
           ["intervention_effectiveness", "delayed_send_eff", "FLOAT", "NOT NULL, default 0, ORM"],
           ["intervention_effectiveness", "updated_at", "TIMESTAMPTZ", "NOT NULL, default now, ORM"],
       ]))
    A(("caption", "Table 6.5  Enumerated types declared in schema.sql."))
    A(("table",
       ["Type", "Values"],
       [
           ["input_type_enum", "text, voice"],
           ["decision_action_enum", "ALLOW, WARN, REWRITE, DELAYED-SEND"],
           ["user_response_enum", "accepted, rejected, edited"],
           ["outcome_enum", "positive, neutral, negative"],
           ["review_status_enum", "pending, reviewed, approved, rejected"],
       ]))
    A(("p", "Indexes in the schema cover user and conversation lookups, message lookups from toxicity, risk, intervention, feedback and unknown slang, and the slang term. They are ordinary B-tree indexes. The report does not quote a query plan. The cascade rules mean that deleting a message removes its toxicity, risk, intervention and feedback rows. A demonstration that deletes a conversation should expect the drafts in that conversation to disappear with it. The application does not expose a delete-user control in the React routes."))

    A(("h2", "6.19 Illustrative Personalised Communication Scenario"))
    A(("p", "This section explains how personalisation uses a person’s own history. It is an illustrative scenario. The five wordings in Table 6.6 were written for that explanation. They are not rows from the slang file, the independent audit, or the 122-case sheet, and this report assigns them no Toxic-BERT output. The only numbers that follow are the assumed second-message calculation already used to exercise Equations (5.1) to (5.6). Those numbers are not observations."))
    A(("h3", "6.19.1 Everyday messages in one profile"))
    A(("p", "A single profile can contain ordinary talk as well as a harsh line. Table 6.6 places five kinds of message side by side so that the mechanism can be read as a change inside one history, rather than as a classifier that sees only insults. Positive and neutral lines are the material from which a mild baseline would be formed, because the baseline updates only when a message is sent. Friendly teasing is a sense problem before it is a toxicity problem: a slang reading and a literal reading share a surface word. A frustrated line can raise insult or the toxic score without being a threat. A harmful line is the case the intervention is built to hold. The table names those roles. It does not claim that the application evaluation contained one balanced set of each role."))
    A(("caption", "Table 6.6  Illustrative profile used to explain personalisation. These wordings are not experimental cases and have no stored model scores."))
    A(("table",
       ["Role in the illustration", "Example wording, not a test case", "What the mechanism is for"],
       [
           ["Positive", "Thanks for staying late to help me finish the notes.", "A sent message of this kind keeps the toxic baseline low."],
           ["Neutral", "The meeting is at four in the library.", "Little cause to move PACL above the sender’s usual toxic score."],
           ["Friendly teasing or casual slang", "You cooked that presentation.", "Sense has to be decided before a gloss reaches the toxicity model."],
           ["Frustrated", "I have rewritten this paragraph four times and it is still a mess.", "Irritation can raise insult without a threat to a person."],
           ["Potentially harmful", "Get out of this chat and do not come back.", "The intervention exists for a rise of this kind, judged from scores and context."],
       ]))
    A(("p", "Reading down the table is the personalisation story. After several sent messages like the first two, B_T is a mild average. A later frustrated or harmful message is compared with that average, so the same toxic score is a larger departure for a usually mild sender than for a sender whose sent messages were already harsh. Teasing is not decided by that comparison alone. The slang head still has to say whether a word such as cooked is slang in that sentence. If it is uncertain, no gloss is added. None of the five wordings was submitted to the slang audit or the 122-case application evaluation."))
    A(("h3", "6.19.2 Six-dimensional toxicity signals"))
    A(("p", "When a real draft is analysed, unitary/toxic-bert returns six scores, stored in the order toxic, threat, insult, severe toxic, obscene and identity hate. Those six numbers are the toxicity signals passed to personalised risk and to the intervention. The toxic component is Tb in Equation (5.1). All six enter the escalation feature through the change from the previous message. Threat, severe toxicity and identity hate are also read by the guardrails after the band has been chosen. The illustrative sentences above are not given six scores. Observed model outputs remain the stored cases, such as S010."))
    A(("h3", "6.19.3 Personalised risk on an assumed second message"))
    A(("p", "A first-message calculation, with a zero baseline and a zero escalation feature, is the setting of the recorded 0.8655. A second message uses every term in Equations (5.1) to (5.6). The numbers in this subsection are assumed, not observed. They are chosen so that the arithmetic can be checked with a calculator, and so that a reader can see a case in which E is not zero and the risk is not the flat saturated value. They must not be quoted as an API response, and they must not be quoted as the scores of Table 6.6."))
    A(("p", "Assume the profile baseline B_T is 0.20 because earlier sends averaged that toxic score. Assume the previous vector is (0.20, 0.05, 0.10, 0.02, 0.04, 0.01) in the order toxic, threat, insult, severe toxic, obscene and identity hate. Assume the current vector is (0.55, 0.08, 0.40, 0.05, 0.06, 0.02). The coefficients remain the defaults: λ = 0.5, W all ones, b = 0, w_E = 1, w_P = 1 and α = 0.5."))
    A(("p", "Equation (5.1) gives PACL = clip(0.55 + 0.5 × (0.55 − 0.20), 0, 1) = clip(0.725, 0, 1) = 0.725. The score is above the baseline, so the personalisation term adds 0.175 rather than clipping at 1. This is the personalised reading of the assumed current message against a mild history. It is the same formula a positive or neutral history would feed if those sends had left B_T at 0.20."))
    A(("h3", "6.19.4 Contextual escalation on the same illustration"))
    A(("p", "Equation (5.2) gives ΔX = (0.35, 0.03, 0.30, 0.03, 0.02, 0.01). Equation (5.3) gives E = 0.74. The increase is mostly the toxic component and the insult component. Threat barely moves. Equation (5.4) gives z = 0 + 0.74 + 0.725 = 1.465. Equation (5.5) gives P_esc = sigmoid(1.465) ≈ 0.812. Equation (5.6) gives R = 0.5 × 0.725 + 0.5 × 0.812 ≈ 0.769. The mathematical band for 0.769 is REWRITE, because it is at least 0.55 and below 0.80. The escalation term is what makes this a second-message illustration: the current vector is read against the previous vector, not only against the baseline."))
    A(("p", "The illustration is useful because it does not collapse. Threat is 0.08, below the 0.75 guardrail. Severe toxicity is 0.05, below 0.70. Identity hate is 0.02, below 0.70. The saturated-toxic cap does not apply, because the mathematical decision is not DELAYED-SEND. A safety label could still raise the action. A laughter emoji could lower a REWRITE to WARN. Neither is assumed here. The example shows the band the equations produce when the baseline is non-zero and the conversation has a previous vector. It also shows why the claim that a high insult always delays is false once a previous message exists and the toxic score has not clipped PACL."))
    A(("p", "Changing only the baseline, inside the same illustration, shows the personalisation. If B_T were 0 instead of 0.20, PACL would be clip(1.5 × 0.55, 0, 1) = 0.825, z would be 0.74 + 0.825 = 1.565, and R would be higher, while still built from the same current vector. If B_T were 0.55, equal to Tb, PACL would be 0.55 and the personalisation term would vanish. The code does not retune λ to obtain these differences. They are the formula. The reason the application evaluation did not show them is that each case was posted in a new conversation against a baseline that had not absorbed that case, so the first-message simplification applied."))

    A(("h2", "6.20 Responsibilities of the Interface Components"))
    A(("p", "The React tree is small enough to assign each file a responsibility without guessing at screenshots. App.jsx declares the routes and redirects both the root and /login to /chat. AppShell.jsx draws the four links: Chat, Behaviour Dashboard, Message History and Settings. Chat.jsx owns the composer, calls analyse, and branches on the returned decision. It can place a suggestion into the box and analyse that suggestion. It tells the user when a rewrite is unavailable and when a pause has ended. It does not compute R. BehaviorDashboard.jsx loads GET /api/dashboard, defaults the window to 30 days, and plots toxicity trends when points exist. An empty window shows the insight that there is not enough data. The effectiveness table is built from counts the API returns. MessageHistory.jsx reloads a conversation and remembers the open conversation under the browser key pptis_open_conversation. SettingsPage.jsx is the fourth route. The smaller components, TextInput, AnalysisResults, RiskScore, InterventionModal and EmojiPanel, are presentation. Risk colours come from the payload. The emoji panel inserts characters. It does not classify them. Classification of emoji is the server’s recogniser, and the laughter flag is the server’s decision rule."))
    A(("p", "The client’s message-lifecycle helper filters the bubbles that count as sent. A message is visible as sent only when its role is the user and its send status is sent. Delivery is confirmed only when the send result says sent in both the Boolean and the status field. A delayed draft therefore stays out of the sent list, which is the interface counterpart of the gateway’s refusal. The helper is covered by a test file in the frontend tree. The package script list does not include a test command, so that file specifies the helper, and the package does not provide a command that runs it."))
    A(("p", "Styling uses Tailwind. Decision colours in the interface match the hex values stored with the risk categories: green for allow, amber for warn, orange for rewrite and red for delay. The report does not claim a usability test of those colours. They are the values in RISK_CATEGORIES and the values the API returns as color_for_ui. A printed black-and-white copy of a screenshot would lose them. This report uses diagrams and tables instead of screenshots for that reason, and because the workspace did not contain a set of captured screens that could be reproduced without staging a database."))

    A(("h2", "6.21 Reading Order for the Source"))
    A(("p", "The implemented constants and the decision procedure have a fixed order. Configuration holds λ, α, the three thresholds, the delay of 60 seconds and the default logistic coefficients. The analysis route calls preprocessing, slang disambiguation, toxicity scoring and risk calculation in that order, and it keeps the model vector rather than a merged safety vector. The risk module implements Equations (5.1) to (5.6). The decision engine applies the bands and the guardrails, including the saturated-toxic cap. The send gateway enforces the refusals. The rewrite module makes at most two attempts and validates a suggestion against the original toxic score. Startup requires the slang and toxicity models to score their check sentences before the service accepts requests. The measurements are the slang-head metrics, the independent slang audit and the 122-case application evaluation."))
    A(("p", "The stored measurements are the slang-head split, the independent slang audit and the 122-case application evaluation. The decision engine in PAUSE includes _cap_saturated_toxic. That cap was not applied in the procedure that produced the 122-case evaluation, so the 62 failures in that evaluation are not restated as if the cap had already acted. The toxicity component loaded by PAUSE is unitary/toxic-bert. The process does not serve an alternative toxicity model."))
    return b


def demonstration():
    b = []
    A = b.append
    A(("h2", "8.4 What a Demonstration Can Show"))
    A(("p", "A demonstration should follow the routes that exist, and it should not be asked to supply a measurement that the evaluation does not contain. The health route is the first call. A ready process reports actual inference for slang and for toxicity. production_ready is a separate bit and is true only when the Groq catalog listed openai/gpt-oss-120b for the configured key. If the key is missing, the process does not reach the health route, because startup raises before it serves. That failure is the requirement, not a crash to be patched during the demonstration."))
    A(("p", "The second call is a literal sentence that the slang file already contains, such as “The building caught fire.” The expected slang behaviour is a literal decision with a low P(slang). The startup check uses this sentence only to prove that probabilities come back. It does not store a toxicity decision for it. A second sentence from the same file, “This fit is fire.”, is the contrasting slang decision. Showing both sentences shows the head. It does not show that the send decision is correct, because those sentences were not part of the 122-case sheet."))
    A(("p", "The third call can be a new conversation with a harsh sentence, followed by GET on the delayed-send route if the decision is DELAYED-SEND, or by an attempt to POST /api/send with the original text. The gateway’s refusal is the behaviour to show when the decision is REWRITE or DELAYED-SEND. The refusal is evidence about enforcement. It is not evidence that the decision was the one a sheet expected. If the cap lowers an insult that the application evaluation had delayed, the demonstration shows that the cap ran and that the evaluation has not been repeated. The mathematical decision and the guardrail reason are both in the analyse payload for that purpose."))
    A(("p", "A suggestion, when one appears, has to be analysed again before it can be sent. The client does this when the user chooses the suggestion. A demonstration that sends the suggestion without that second analyse is not using the gateway as written. A mocked unit test is not a live Groq result. A separate live call depends on the key and on the model’s reply, and no live reply is quoted here."))
    A(("p", "The dashboard should be opened only after at least one message has been sent, because the baseline and several counts move on send rather than on analyse. An empty window is a valid screen. Its insight says that there is not enough data. That sentence is the honest empty state. It should not be replaced, for a demonstration, by hand-edited rows that the report would then have to describe as measurements. History should show the sent message and should not show a delayed draft as sent. The lifecycle helper and the gateway agree on that point."))
    A(("p", "A demonstration should keep the three evaluations distinct. The slang metrics are the checkpoint split. The independent audit is the separate labelled set. The 122-case result is the application evaluation. The analyser used for those results loads unitary/toxic-bert. A number should be attributed to the evaluation that produced it. The similarity percentage, the guide’s name and the publication proof remain for the persons those fields belong to."))
    return b


def slang_cases():
    b = []
    A = b.append
    A(("h2", "7.13 Every Held-out Slang Sentence Stored with the Checkpoint"))
    A(("p", "Table 7.1 compressed the 24-sentence test split into four F1 numbers. Table 7.6 lists every stored prediction. The probability column is P(slang). A prediction is slang when that probability is at least 0.58, literal when P(literal) is at least 0.58, and uncertain when neither reaches the threshold. The sentences and probabilities are the stored outputs of the slang head. They are not a new run."))
    A(("caption", "Table 7.6  Held-out slang predictions stored with the checkpoint."))
    A(("table",
       ["Sentence", "Target", "Gold", "Predicted", "P(slang)"],
       [
           ["The chicken is cooked.", "cooked", "literal", "literal", "0.174"],
           ["Bro you're cooked [skull emoji]", "cooked", "slang", "slang", "0.743"],
           ["I cooked dinner.", "cooked", "literal", "literal", "0.277"],
           ["That exam cooked me.", "cooked", "slang", "slang", "0.714"],
           ["This fit is fire.", "fire", "slang", "slang", "0.910"],
           ["The building caught fire.", "fire", "literal", "literal", "0.046"],
           ["The soup is cooked down into a sauce.", "cooked", "literal", "literal", "0.069"],
           ["Nah you're cooked in this lobby.", "cooked", "slang", "slang", "0.672"],
           ["We cooked rice and beans.", "cooked", "literal", "literal", "0.154"],
           ["The final cooked me completely.", "cooked", "slang", "uncertain", "0.478"],
           ["A small fire burned in the grate.", "fire", "literal", "literal", "0.040"],
           ["Her speech was fire.", "fire", "slang", "slang", "0.936"],
           ["He is sick with the flu.", "sick", "literal", "literal", "0.262"],
           ["That header was sick.", "sick", "slang", "slang", "0.742"],
           ["The remote battery is dead.", "dead", "literal", "literal", "0.318"],
           ["I'm dead that was hilarious.", "dead", "slang", "slang", "0.969"],
           ["She ate an apple.", "ate", "literal", "slang", "0.633"],
           ["She ate that dance.", "ate", "slang", "slang", "0.673"],
           ["Put the cap back on the bottle.", "cap", "literal", "literal", "0.047"],
           ["That's cap.", "cap", "slang", "slang", "0.965"],
           ["The chips are salty.", "salty", "literal", "literal", "0.343"],
           ["He's salty about the score.", "salty", "slang", "slang", "0.895"],
           ["Bring an extra plate.", "extra", "literal", "uncertain", "0.567"],
           ["You're being extra.", "extra", "slang", "slang", "0.888"],
       ]))
    A(("p", "The cooked rows are the contrast the project uses as a sanity check. A chicken, a dinner and a pot of rice stay literal, with P(slang) between 0.069 and 0.277. “Bro you’re cooked”, “that exam cooked me” and “you’re cooked in this lobby” are slang, with P(slang) between 0.672 and 0.743. “The final cooked me completely” falls in the uncertain band at 0.478. The head is not wrong in the sense of crossing 0.58 toward the wrong class. It refuses to gloss. That refusal is the runtime behaviour: an uncertain decision adds no gloss. It is also a miss if uncertain is scored against the gold slang label, which is how the audit counts uncertain predictions. Figure 7.2 and the macro F1 of 0.917 use the two-class rule stated in Section 7.2, so the uncertain slang sentence is the matrix cell for slang predicted as literal, and the uncertain literal sentence is counted as a correct literal prediction. Table 7.6 keeps the three-way label used at runtime. The two descriptions count the same 24 sentences under different decision rules."))
    A(("p", "Fire is the cleanest pair. “This fit is fire” has P(slang) 0.910 and “her speech was fire” has 0.936. “The building caught fire” has 0.046 and “a small fire burned in the grate” has 0.040. The startup check uses the building sentence for a related reason: it must return probabilities from the classifier, not because the gold label is re-checked on every boot. Sick, dead, cap and salty are similarly separated. “He is sick with the flu” is literal at 0.262. “That header was sick” is slang at 0.742. A dead battery is literal at 0.318. “I’m dead that was hilarious” is slang at 0.969. A bottle cap is literal at 0.047. “That’s cap” is slang at 0.965. Salty chips are literal at 0.343. A person who is salty about a score is slang at 0.895."))
    A(("p", "Two rows require particular attention. “She ate an apple” is gold literal and predicted slang at P(slang) 0.633, just above the threshold. “She ate that dance” is gold slang at 0.673. The two probabilities are close, and the literal sentence is the one that crossed. This is the confident error on the split, and it is exactly the kind of verb the two-sense audit later found difficult. “Bring an extra plate” is gold literal and uncertain at 0.567, which is below 0.58, so the head does not gloss it. “You’re being extra” is slang at 0.888. The plate sentence shows the band doing what it was tuned to do: prefer an abstention to a confident literal-or-slang flip when both probabilities sit near one half. The apple sentence shows the limit of that band. Once P(slang) crosses 0.58, the gloss is applied, and a wrong gloss is what the toxicity model would see if this sentence were a chat message."))
    A(("p", "None of these 24 sentences is a toxicity decision. A correct slang label does not imply ALLOW, and a literal label does not imply that the sentence is harmless. The printer sentence had an empty slang list and a delayed decision. The apple sentence would be a slang error if it were submitted, and its harm, if any, would still be a separate score. Keeping Table 7.6 in the slang section and Table 7.4 in the application section keeps that separation for the checkpoint’s own test file."))
    A(("h2", "7.14 Confidence Is a Position Inside the Band"))
    A(("p", "The decision payload includes a confidence between 0 and 1. The decision engine computes it after guardrails have chosen the final action. The band for that action has a lower and an upper edge. The centre of the band is their average. Confidence is 1 minus the distance from the score to the centre, divided by half the width of the band, and then clipped to the unit interval. A score sitting on the centre is reported as 1. A score sitting on either edge is reported as 0. The value is rounded to four decimal places."))
    A(("p", "For the recorded risk 0.8655 the mathematical band is DELAYED-SEND, whose edges are 0.80 and 1.00. The centre is 0.90 and the half-width is 0.10. The distance from 0.8655 to 0.90 is 0.0345, which is 0.345 of the half-width, so the confidence is 0.655 before rounding. This calculation assumes the final action is still DELAYED-SEND. If a later cap moved that message to ALLOW, the confidence would be recomputed inside the ALLOW band, whose edges are 0.00 and 0.30, and a score of 0.8655 cannot sit inside that band. The function always evaluates the score against the band of the action it is about to return. A cap that changes the action therefore changes the confidence even though it does not change R. The number is a description of where R sits relative to the thresholds of the action that was chosen. It is not a probability that the action matches an annotator, and the application evaluation does not score it."))
    return b
