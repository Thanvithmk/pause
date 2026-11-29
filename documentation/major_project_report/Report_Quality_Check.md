# Phase-II report — quality check

The academic project title is “Personalized Predictive Toxicity Intervention System with Adaptive Behavioral Learning.” The implemented application is named PAUSE. The title page, certificate, plagiarism check and acknowledgement use the academic title. The body uses PAUSE for the software.

Checked against the NHCE Department of Artificial Intelligence & Machine Learning instructions for the Project Work Phase-II report (22AIM74) and against the source in `pptis-plus-plus/`.

## Files

| Deliverable | Path |
|---|---|
| Word report | `documentation/major_project_report/PAUSE_Major_Project_Report.docx` |
| PDF | `documentation/major_project_report/PAUSE_Major_Project_Report.pdf` |
| Figures | `documentation/major_project_report/figures/` (13 PNG diagrams) |
| This checklist | `documentation/major_project_report/Report_Quality_Check.md` |
| References | `documentation/major_project_report/References_and_Citations.md` |

The PDF was exported from the Word file with LibreOffice, after the contents page numbers were filled from that export. Spot checks match: Table 6.4, the database column structure, begins on Arabic page 58, Section 6.19 is on page 61, Section 7.1.1 is on page 66, Chapter 8 begins on page 86, and the publication placeholder is on page 93. The configured delay is 60 seconds. PAUSE is presented as a communication-safety layer with a standalone messaging platform and an API for a host application. No third-party product is named as an already connected client. The personalisation example in Section 6.19 is labelled illustrative and is not part of the stored experiments.

## Length

| Count | Value |
|---|---|
| PDF pages in total | 106 |
| Unnumbered front matter | Title, certificate, plagiarism certificate |
| Roman preliminary pages | i–x (abstract through the lists) |
| Arabic body pages | 1–93 |

The departmental rule excludes the cover, certificate, contents, lists of figures and tables, and the abstract from the 80-page minimum. The Arabic body, which starts at Chapter 1 and runs through the publication placeholder, is 93 pages. That meets the minimum.

It is shorter than the approximate target of 100 body pages. Further length would have repeated material or added text that is not in the implementation, the stored evaluations, or the ten-paper review.

## Formatting

| Item | Result |
|---|---|
| Paper | A4 (8.27 in × 11.69 in) |
| Body font | Times New Roman, 12 pt |
| Abstract font | Calibri, 12 pt, in the Word styles. The PDF may substitute another sans serif if Calibri is not installed. |
| Line spacing | 1.5 |
| Margins | Left 1.25 in, right 1.00 in, top 0.75 in, bottom 0.75 in |
| Header | `22AIM74-PAUSE` and `Department of AIML, NHCE` on numbered pages |
| Page numbers | Roman on the preliminary section, Arabic from Chapter 1 |
| Binding note on the title page | Coffee-brown cover, hard binding, copies = 1 + number of students |

## Structure

Present, in order: title page, project certificate, plagiarism certificate, abstract, acknowledgement, contents, list of figures, list of tables, Chapters 1–8, a closing conclusion, references, and a publication page.

The publication page states that no acceptance mail, payment receipt, or conference certificate was in the workspace. It does not invent one.

## Numbering

Chapters, sections, and subsections use decimal numbering. Figures and tables are numbered by chapter (Figure 1.1 through Figure 7.5, Table 3.1 through Table 7.6). Equations (5.1) through (5.6) are the risk definitions taken from `risk_calculation.py`. Each figure and table is cited in the chapter text. The lists of figures and tables use the same captions.

## What was not invented

- Student names, USNs, the guide’s name, designation, and signatures are placeholders.
- The plagiarism certificate leaves the similarity percentage, the date, the attempt, and the signatures blank. The acceptable maximum printed from the template is 25%.
- Chapters 2 and 3 follow the ten-paper literature review supplied for this project. Each paper was checked against its publication record before it was cited. Accuracies quoted from those papers are marked as the papers’ own results. They are not PAUSE results.
- No new test run was executed for this report. Slang metrics come from `backend/models/slang_literal_metrics.json` and `docs/SLANG_CLASSIFIER_VALIDATION.md` (1 November 2026). The application sheet comes from `docs/PPTIS_Test_Performance_Summary.md` and `docs/PPTIS_Failure_Investigation_Report.md` (14 November 2026).
- Table 5.2 and Section 6.19 are calculations from the coded formulas with stated inputs. They are labelled as calculations, not as API responses.
- The saturated-toxic cap in the current decision engine is described as source that post-dates the 14 November sheet. The sheet’s 49.2% agreement was not recomputed.
- Diagrams are drawn from the source. There are no fabricated screenshots.
- Older notes that mention a light-weight toxicity mode are identified as earlier documents. The current analyser loads `unitary/toxic-bert` only.

## Still required before binding

1. Replace every `[Student Name]` and `[USN]`, and confirm how many students are on the team. The title page currently leaves four lines, matching the acknowledgement template.
2. Replace `[Guide Name]` and `[Designation]`.
3. Obtain the plagiarism check and complete that certificate. Only two attempts are allowed, and the limit is 25%.
4. Sign the project certificate and the plagiarism certificate.
5. Insert a publication proof only if a paper exists.
6. Print on A4 and bind in a coffee-brown hard cover. Copies: one departmental copy plus one per student.
7. If Word substitutes fonts when the file is opened, confirm that the abstract remains Calibri 12 pt and the body remains Times New Roman.
