"""Assemble the PAUSE Phase-II report."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from content_expand import design_extra, results_extra
from content_last import demonstration, last_extra, slang_cases
from content_more import implementation_extra
from content_part1 import part1
from content_part2 import part2
from content_part3 import part3
from make_figures import main as make_figures
from render_docx import build_document

FIG = ROOT.parent / "figures"
OUT = ROOT.parent / "PAUSE_Major_Project_Report.docx"

ABSTRACT = [
    "This report presents the major project titled “Personalized Predictive Toxicity Intervention System with Adaptive Behavioral Learning.” The application developed as the implementation of that project is named PAUSE. PAUSE is an intelligent, context-aware communication safety layer for digital messaging platforms. Before a typed draft is treated as sent, the safety engine analyses it and chooses one of four actions: allow, warn, rewrite, or delay. The engine is the centre of the system. The messaging interface is one way of using it. PAUSE supports two deployments of that same engine. As a standalone communication platform, it provides its own chat interface, conversation management and behaviour dashboard, with the safety engine inside the send path. As an integrated communication safety layer, the engine is offered through its API, so a host messaging application can request analysis and risk assessment and enforce the returned action in its own workflow. The interface shipped with the project is a React application. The service is a Flask application. The store is PostgreSQL.",
    "A message is preprocessed without stripping emoji. Phrases are looked up in a Gen Z vocabulary of 266,473 rows, and emoji are looked up in a table of 5,034 rows. Dictionary terms are then classified as slang, literal or uncertain by a frozen xlm-roberta-base encoder and a linear head. The required threshold is 0.58. Only a slang decision adds a gloss. Toxicity is scored by unitary/toxic-bert on six labels. Up to five earlier messages are included when they fit in a 512-token window, and the current sentence is attributed so that it does not simply inherit the window’s score.",
    "Personalised Adaptive Contextual Liability compares the current toxic score with the sender’s baseline. The conversational escalation layer takes the six-dimensional change from the previous message. A logistic function of that change and of the liability produces an escalation probability. Final risk is an equal average of the liability and the escalation probability. The constants λ and α are fixed at one half. Thresholds at 0.30, 0.55 and 0.80 select the four actions. Guardrails may raise the action, and in defined cases may lower it, without changing the stored risk. A rewrite is requested from the Groq model openai/gpt-oss-120b only when the action is rewrite, and it is kept only when a second score says the suggestion is safer. A delay lasts 60 seconds in the current configuration and does not release the original wording.",
    "The measurements quoted in the report are the ones stored with the project. On the slang head’s 24-sentence test split, macro F1 is 0.917. On an independent audit of 136 labelled sentences, macro F1 is 0.825, and sentences that use a word in two senses are the weak category. A 122-case application evaluation agreed with the expected intervention on 60 cases, a rate of 49.2 percent. That rate is intervention agreement on an evaluation aimed mainly at harmful and challenging messages. It is not a toxicity-classification accuracy, and it is not combined with the slang figures. The report treats the disagreement as a result, concentrated in saturated insult scores, paraphrased identity harm, evasion, and quoted speech. It does not replace the evaluation with an undocumented rerun.",
]
KEYWORDS = (
    "toxicity detection, conversational risk, slang disambiguation, delayed send, text rewriting"
)


def word_count(blocks):
    total = 0
    for block in blocks:
        if block[0] in {"p", "bullet", "caption", "eq"}:
            total += len(block[1].split())
        elif block[0] in {"chapter", "h2", "h3"}:
            total += len(" ".join(block[1:]).split())
    return total


def collect_toc(blocks):
    toc = []
    lof = []
    lot = []
    for block in blocks:
        if block[0] == "chapter":
            title = block[1] if not block[2] else f"{block[1]}    {block[2]}"
            toc.append((title, ""))
        elif block[0] in {"h2", "h3"}:
            toc.append((block[1], ""))
        elif block[0] == "caption" and block[1].startswith("Figure"):
            lof.append((block[1], ""))
        elif block[0] == "caption" and block[1].startswith("Table"):
            lot.append((block[1], ""))
    return toc, lof, lot


def load_pages():
    path = ROOT / "toc_pages.json"
    if not path.is_file():
        return {}
    import json
    return json.loads(path.read_text())


def main():
    make_figures()
    blocks = part1() + part2() + part3()
    design = design_extra()
    results = results_extra() + slang_cases()
    more = implementation_extra() + last_extra()
    ch6 = next(i for i, block in enumerate(blocks) if block[0] == "chapter" and block[1] == "CHAPTER 6")
    ch7 = next(i for i, block in enumerate(blocks) if block[0] == "chapter" and block[1] == "CHAPTER 7")
    ch8 = next(i for i, block in enumerate(blocks) if block[0] == "chapter" and block[1] == "CHAPTER 8")
    blocks = (
        blocks[:ch6]
        + design
        + blocks[ch6:ch7]
        + more
        + blocks[ch7:ch8]
        + results
        + blocks[ch8:]
    )
    closing = next(i for i, block in enumerate(blocks) if block[0] == "chapter" and block[1] == "CONCLUSION")
    blocks = blocks[:closing] + demonstration() + blocks[closing:]
    abstract_words = sum(len(p.split()) for p in ABSTRACT)
    body_words = word_count(blocks)
    print(f"abstract words {abstract_words}")
    print(f"body words {body_words}")
    toc, lof, lot = collect_toc(blocks)
    pages = load_pages()
    prelim = [
        ("ABSTRACT", pages.get("ABSTRACT", "—")),
        ("ACKNOWLEDGEMENT", pages.get("ACKNOWLEDGEMENT", "—")),
        ("CONTENTS", pages.get("CONTENTS", "—")),
        ("LIST OF FIGURES", pages.get("LIST OF FIGURES", "—")),
        ("LIST OF TABLES", pages.get("LIST OF TABLES", "—")),
    ]
    toc = [(left, pages.get(left, "—")) for left, _ in toc]
    lof = [(left, pages.get(left, "—")) for left, _ in lof]
    lot = [(left, pages.get(left, "—")) for left, _ in lot]
    toc = prelim + toc
    build_document(OUT, ABSTRACT, KEYWORDS, toc, lof, lot, blocks, FIG)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
