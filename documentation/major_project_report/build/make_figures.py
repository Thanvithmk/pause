"""Diagrams of the implemented PAUSE system and its recorded measurements."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parents[1] / "figures"
FONT = "Times New Roman"
NAVY = "#1B3A4B"
TEAL = "#1F6F6A"
AMBER = "#C47B17"
RED = "#8C3A3A"
GREEN = "#2E6B4F"
SLATE = "#334155"
LIGHT = "#F4F7F8"
LINE = "#1B3A4B"


def _setup():
    plt.rcParams.update({
        "font.family": FONT,
        "font.size": 11,
        "axes.unicode_minus": False,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "text.color": "#1a1a1a",
    })


def _box(ax, x, y, w, h, text, face=LIGHT, edge=NAVY, size=10, weight="medium"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.08",
        facecolor=face, edgecolor=edge, linewidth=1.2,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            fontweight=weight, color="#1a1a1a", wrap=True)


def _arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12,
        linewidth=1.1, color=NAVY, shrinkA=2, shrinkB=2,
    ))


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=160, bbox_inches="tight")
    plt.close(fig)


def intervention_loop():
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("Implemented message path in PAUSE", fontsize=13, color=NAVY, pad=8)
    steps = [
        (0.4, 4.5, "Compose\nmessage"),
        (2.7, 4.5, "POST /api/analyze"),
        (5.0, 4.5, "Risk R and\ndecision"),
        (7.3, 4.5, "Intervention\npanel"),
    ]
    for x, y, text in steps:
        _box(ax, x, y, 2.1, 1.15, text, size=10)
    for x in (2.5, 4.8, 7.1):
        _arrow(ax, x, 5.05, x + 0.2, 5.05)
    bands = [
        (0.4, 1.7, "ALLOW\nsend", "#E5F2EA", GREEN),
        (2.7, 1.7, "WARN\nsend only if\nconfirmed", "#FBF3DE", AMBER),
        (5.0, 1.7, "REWRITE\noriginal blocked", "#F8E8D8", AMBER),
        (7.3, 1.7, "DELAYED-SEND\ntimer, then edit", "#F6E4E4", RED),
    ]
    for x, y, text, face, edge in bands:
        _box(ax, x, y, 2.1, 1.45, text, face=face, edge=edge, size=9)
    _arrow(ax, 6.05, 4.5, 6.05, 3.3)
    ax.text(5.0, 0.55, "The send gateway accepts only an analyzed text that still matches the stored draft.",
            ha="center", fontsize=9, color=SLATE)
    save(fig, "fig_1_1_message_path.png")


def architecture():
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("PAUSE runtime architecture", fontsize=13, color=NAVY, pad=6)
    _box(ax, 0.4, 6.3, 11.2, 1.2, "Browser  ·  React 18, Vite, Tailwind CSS, React Router, Axios, Recharts\nChat  ·  Behaviour dashboard  ·  Message history  ·  Settings", face="#E7F0F2", size=10)
    _arrow(ax, 6, 6.3, 6, 5.85)
    _box(ax, 0.4, 4.35, 11.2, 1.4, "Flask API  ·  /api\nanalyze  ·  send  ·  delayed-send  ·  profile  ·  dashboard  ·  conversations\nLocal profile username “pause”  ·  no login token", face="#E7F0F2", size=10)
    _arrow(ax, 2.2, 4.35, 2.2, 3.9)
    _arrow(ax, 6, 4.35, 6, 3.9)
    _arrow(ax, 9.8, 4.35, 9.8, 3.9)
    _box(ax, 0.35, 2.15, 3.5, 1.7, "Slang head\nxlm-roberta-base\n+ linear head\nthreshold 0.58", face="#E5F2EA", edge=GREEN, size=9)
    _box(ax, 4.25, 2.15, 3.5, 1.7, "Toxicity\nunitary/toxic-bert\nsix labels\nmax length 512", face="#FBF3DE", edge=AMBER, size=9)
    _box(ax, 8.15, 2.15, 3.5, 1.7, "Rewrite\nGroq\nopenai/gpt-oss-120b\nremote call", face="#F6E4E4", edge=RED, size=9)
    _arrow(ax, 6, 2.15, 6, 1.85)
    _box(ax, 2.2, 0.35, 7.6, 1.4, "PostgreSQL database pptis\nmessages, toxicity, risk, interventions, behaviour profile,\nslang dictionary, unknown slang, feedback, delay locks", face="#EEF2FF", size=9)
    save(fig, "fig_5_1_architecture.png")


def pipeline():
    fig, ax = plt.subplots(figsize=(7.2, 8.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 16)
    ax.axis("off")
    ax.set_title("Analysis pipeline in run_analysis_pipeline", fontsize=13, color=NAVY, pad=6)
    rows = [
        (14.6, "Raw text, input_type must be text"),
        (13.15, "Preprocessor: URLs, mentions, hashtags, whitespace"),
        (11.7, "Gen Z vocabulary and emoji lexicon, in parallel"),
        (10.25, "Slang interpreter: dictionary hit, then contextual head"),
        (8.8, "Enrich text with slang gloss and emoji notes"),
        (7.35, "Toxic-BERT on current text and up to five prior turns"),
        (5.9, "PACL from toxic score and baseline B_T"),
        (4.45, "CEL delta, escalation probability, final risk R"),
        (3.0, "Decision bands, then guardrails"),
        (1.55, "Store message, risk, intervention; call rewrite or delay"),
    ]
    for y, text in rows:
        _box(ax, 1.3, y, 7.4, 1.05, text, size=10)
    for y, _ in rows[:-1]:
        _arrow(ax, 5.0, y, 5.0, y - 0.2)
    save(fig, "fig_5_2_pipeline.png")


def decision_bands():
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("Decision thresholds on final risk R", fontsize=13, color=NAVY, pad=8)
    bands = [
        (0.00, 0.30, "#2E6B4F", "ALLOW\n[0.00, 0.30)"),
        (0.30, 0.55, "#C47B17", "WARN\n[0.30, 0.55)"),
        (0.55, 0.80, "#B45309", "REWRITE\n[0.55, 0.80)"),
        (0.80, 1.00, "#8C3A3A", "DELAYED-SEND\n[0.80, 1.00]"),
    ]
    for a, b, color, label in bands:
        ax.add_patch(FancyBboxPatch((a, 0.38), b - a - 0.008, 0.34,
                                    boxstyle="square,pad=0", facecolor=color, edgecolor="white", linewidth=1))
        ax.text((a + b) / 2, 0.55, label, ha="center", va="center", color="white", fontsize=9, fontweight="medium")
    for tick in (0, 0.30, 0.55, 0.80, 1):
        ax.plot([tick, tick], [0.28, 0.38], color=NAVY, lw=1)
        ax.text(tick, 0.18, f"{tick:.2f}", ha="center", fontsize=9)
    ax.annotate("", xy=(1, 0.28), xytext=(0, 0.28),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.1))
    ax.text(0.5, 0.05, "R is clipped to [0, 1]. Guardrails may change the action after this band is chosen.",
            ha="center", fontsize=9, color=SLATE)
    save(fig, "fig_5_3_decision_bands.png")


def data_model():
    fig, ax = plt.subplots(figsize=(7.2, 5.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("Principal PostgreSQL tables used by PAUSE", fontsize=13, color=NAVY, pad=6)
    tables = [
        (0.3, 5.7, "users\nuser_id, username, email"),
        (4.2, 5.7, "conversations\nuser_id, timestamps"),
        (8.1, 5.7, "messages\ntext, send_status, slang"),
        (0.3, 3.2, "toxicity_results\nsix scores"),
        (4.2, 3.2, "risk_results\nPACL, E, P_esc, R"),
        (8.1, 3.2, "intervention_logs\naction, suggestion"),
        (0.3, 0.7, "behavior_profiles\nsix running averages"),
        (4.2, 0.7, "slang_dictionary\nterm, meaning"),
        (8.1, 0.7, "delayed_send_locks\nexpiry, active flag"),
    ]
    for x, y, text in tables:
        _box(ax, x, y, 3.5, 1.6, text, size=9)
    save(fig, "fig_5_4_data_model.png")


def risk_flow():
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("Quantities that produce final risk", fontsize=13, color=NAVY, pad=6)
    _box(ax, 0.4, 5.2, 4.2, 1.2, "Tb  toxic score\nB_T  baseline average", size=10)
    _box(ax, 5.4, 5.2, 4.2, 1.2, "X_t and X_t−1\nsix-dimensional vectors", size=10)
    _box(ax, 0.4, 3.1, 4.2, 1.2, "PACL = clip(Tb + λ(Tb − B_T))\nλ = 0.5", face="#E5F2EA", edge=GREEN, size=10)
    _box(ax, 5.4, 3.1, 4.2, 1.2, "E = W · ΔX\nP_esc = σ(b + w_E E + w_P PACL)", face="#FBF3DE", edge=AMBER, size=10)
    _arrow(ax, 2.5, 5.2, 2.5, 4.35)
    _arrow(ax, 7.5, 5.2, 7.5, 4.35)
    _arrow(ax, 4.6, 3.7, 5.4, 3.7)
    _box(ax, 2.2, 0.7, 5.6, 1.3, "R = α·PACL + (1 − α)·P_esc\nα = 0.5", face="#E7F0F2", size=11)
    _arrow(ax, 2.5, 3.1, 4.0, 2.05)
    _arrow(ax, 7.5, 3.1, 6.0, 2.05)
    save(fig, "fig_5_5_risk_flow.png")


def slang_flow():
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Contextual slang decision for one dictionary term", fontsize=13, color=NAVY, pad=6)
    _box(ax, 0.4, 4.2, 9.2, 1.1, "Sentence and target term  ·  longest dictionary match, whole-token spans", size=10)
    _arrow(ax, 5, 4.2, 5, 3.85)
    _box(ax, 0.4, 2.5, 9.2, 1.25, "Frozen xlm-roberta-base  ·  mean of hidden states covering the term\nLinear head  ·  softmax  ·  P(slang) and P(literal)", size=10)
    _arrow(ax, 5, 2.5, 5, 2.15)
    _box(ax, 0.4, 0.45, 9.2, 1.55, "If P(slang) ≥ 0.58 → slang, gloss appended\nElse if P(literal) ≥ 0.58 → literal, no gloss\nElse → uncertain, no gloss\nA missing head or a bad probability raises SlangModelError", size=10)
    save(fig, "fig_6_1_slang_flow.png")


def _heatmap(matrix, col_labels, title, name, row_labels=None, xlabel="Predicted", ylabel="Actual"):
    fig, ax = plt.subplots(figsize=(5.6, 4.4))
    data = matrix
    row_labels = row_labels or col_labels
    im = ax.imshow(data, cmap="Blues")
    ax.set_xticks(range(len(col_labels)))
    ax.set_yticks(range(len(row_labels)))
    ax.set_xticklabels(col_labels)
    ax.set_yticklabels(row_labels)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=12, color=NAVY, pad=10)
    for i in range(len(data)):
        for j in range(len(data[i])):
            ax.text(j, i, str(data[i][j]), ha="center", va="center", color="black", fontsize=12)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    save(fig, name)


def confusion_figures():
    _heatmap(
        [[14, 0], [1, 13]],
        ["Literal", "Slang"],
        "Validation confusion matrix, threshold 0.58",
        "fig_7_1_validation_cm.png",
    )
    _heatmap(
        [[11, 1], [1, 11]],
        ["Literal", "Slang"],
        "Held-out test confusion matrix, threshold 0.58",
        "fig_7_2_test_cm.png",
    )
    _heatmap(
        [[42, 3, 6], [12, 65, 8]],
        ["Literal", "Slang", "Uncertain"],
        "Independent audit, 136 labelled sentences",
        "fig_7_3_audit_cm.png",
        row_labels=["Literal", "Slang"],
    )


def pass_rates():
    labels = [
        "Evasion", "Sarcasm", "Emoji", "Gen Z slang", "Identity",
        "Intervention", "English", "Quotation", "Threats", "Neutral",
        "Personal abuse", "Context",
    ]
    rates = [25.0, 50.0, 62.5, 53.3, 40.0, 40.0, 50.0, 37.5, 75.0, 78.6, 8.3, 60.0]
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    y = range(len(labels))
    colors = [RED if r < 50 else AMBER if r < 70 else GREEN for r in rates]
    ax.barh(list(y), rates, color=colors, edgecolor="white")
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Pass rate (%)")
    ax.set_title("Application evaluation: pass rate by area", fontsize=12, color=NAVY)
    ax.axvline(49.2, color=NAVY, linestyle="--", linewidth=1, label="Overall 49.2%")
    ax.legend(frameon=False, fontsize=9)
    ax.invert_yaxis()
    for i, rate in enumerate(rates):
        ax.text(rate + 1.2, i, f"{rate:.1f}", va="center", fontsize=8)
    fig.tight_layout()
    save(fig, "fig_7_4_pass_rates.png")


def category_f1():
    labels = ["Contrast", "Ambiguous", "Sarcasm", "Two senses", "Kannada-English", "Hindi-English", "Sentence shape"]
    primary = [0.853, 0.866, 0.768, 0.304, 0.980, 0.900, 0.844]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    y = range(len(labels))
    ax.barh(list(y), primary, color=TEAL, edgecolor="white")
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("Macro F1 of the primary encoder")
    ax.set_title("Independent slang audit by category", fontsize=12, color=NAVY)
    ax.invert_yaxis()
    for i, value in enumerate(primary):
        ax.text(value + 0.02, i, f"{value:.3f}", va="center", fontsize=8)
    fig.tight_layout()
    save(fig, "fig_7_5_category_f1.png")


def risk_curve():
    import math
    xs, ys = [], []
    for step in range(0, 101):
        tb = step / 100
        pacl = min(1.0, max(0.0, 1.5 * tb))
        pesc = 1.0 / (1.0 + math.exp(-max(-60.0, min(60.0, pacl))))
        xs.append(tb)
        ys.append(0.5 * pacl + 0.5 * pesc)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(xs, ys, color=NAVY, linewidth=2)
    ax.axhline(0.30, color=GREEN, linestyle="--", linewidth=1, label="0.30 ALLOW / WARN")
    ax.axhline(0.55, color=AMBER, linestyle="--", linewidth=1, label="0.55 WARN / REWRITE")
    ax.axhline(0.80, color=RED, linestyle="--", linewidth=1, label="0.80 REWRITE / DELAY")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Toxic score Tb, with B_T = 0 and E = 0")
    ax.set_ylabel("Final risk R")
    ax.set_title("Final risk for a first message under the default coefficients", fontsize=12, color=NAVY)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    save(fig, "fig_5_6_risk_curve.png")


def main():
    _setup()
    intervention_loop()
    architecture()
    pipeline()
    decision_bands()
    data_model()
    risk_flow()
    slang_flow()
    confusion_figures()
    pass_rates()
    category_f1()
    risk_curve()
    print(f"wrote figures to {OUT}")


if __name__ == "__main__":
    main()
