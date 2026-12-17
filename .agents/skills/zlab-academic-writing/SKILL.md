---
name: zlab-academic-writing
description: >-
  Write, edit, and review academic papers, technical reports, and publication-quality
  figures/tables following Princeton ZLab (Zhuang Liu Lab) Writing Guide and Figure & Table Guide.
  Use when drafting a research paper, manuscript, TÜBİTAK report, designing matplotlib/HTML
  academic figures, formatting tables, or reviewing a paper for clarity, rigor, and visual polish.
---

# ZLab Academic Writing & Figure Skill

Synthesized from Princeton ZLab's [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide) and [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide). Apply these rules whenever drafting a manuscript, generating plots, or reviewing academic writing.

---

## 1. Core Writing Principles (Focus & Rigor)

- **Write for the reader, not yourself:** Minimize cognitive load. Do not introduce new terminology or acronyms unless strictly necessary.
- **Explicit core contributions:** State the 2–3 core contributions concisely in both the Abstract and Introduction, and reinforce them in the Conclusion.
- **Evidence matches claims:** Ensure the majority of experiments directly support the core claims, with essential baselines and sensitivity checks.
- **Never overclaim:** Lean rigorous. Add appropriate scope conditions to conclusions; explicitly report negative/null findings and failure cases to build credibility.

---

## 2. Structure & Narrative Flow

- **Section order:** Place **Related Work before Conclusion** by default (not after Introduction) so the narrative flows directly from motivation into method and results.
- **Abstract:** Concise, 10–17 lines maximum.
- **Paragraph discipline:** Keep paragraphs to **5–8 lines** (max 9). Each paragraph makes **one single point** summarizable in one short sentence. Merge 1–2 line fragments.
- **Section titles:** Short (**1–4 words**), specific, and engaging (e.g., *"Does Efficiency Help?"*, *"Where Is the Signal?"*) rather than generic labels (*"Analysis"*). Do not use subsubsections. Never create a section with only one subsection.
- **Introduction boundaries:** Keep method-level specifics (exact hyperparameters, data versions, implementation details) out of the Introduction; put them in the Method section.
- **Conclusion and Discussion:** Go beyond paraphrasing the abstract — add broader implications, policy/practical takeaways, limitations, and concrete future directions.
- **Failure cases:** Include concrete error/failure examples (e.g., specific countries, outlier years, or shock periods) so readers see where the model breaks.

---

## 3. Language Style, Precision & Citations

- **Concise, plain prose:** Cut wordy phrases without losing meaning. Mix short and long sentences.
- **Banned tone & AI clichés:** Never use *delve*, *novel*, *critical*, *great*, or self-congratulatory adjectives. Avoid contractions (`do not`, not `don't`).
- **Minimal dashes:** Avoid em-dashes (`—`) and excessive hyphens (`--`) in prose; use clean punctuation or separate sentences instead.
- **Tense & formatting:** Use consistent simple present tense. Do not overuse bold text or unnecessary capitalization.
- **No unsupported claims:** Never write "it is widely assumed" without a citation.
- **Number precision:** Use sensible precision (e.g., `81.2%` or `0.87`, not `81.234%`) consistently throughout text and tables.
- **Abbreviations:** Define every abbreviation on first use. Keep naming consistent across text, tables, and figures.
- **Verified citations only:** Never invent or guess bibliographic references. Every cited work must be real, accurate, and checked; use topic-headed paragraphs (`**Topic.** ...`) in Related Work (2–4 focused paragraphs).

---

## 4. Publication-Quality Figures & Tables (matplotlib & Layout)

- **Self-contained visuals:** A reader should grasp the core claim just by scanning key figures, tables, and their **detailed captions** (never half-line captions for core results).
- **Typography (critical):**
  - Use **Arial or Helvetica** (sans-serif) for all figure text — never serif fonts in plots.
  - Keep axis labels, ticks, legends, and annotations close to caption size (never tiny).
  - Do not bold entire categories of text in diagrams/plots.
- **Vector PDF & tight cropping:**
  - Always export plots as **vector PDF** (`plt.savefig("fig.pdf", bbox_inches="tight")`) alongside high-DPI PNG (300 DPI) when web/HTML embedding is also needed.
  - Crop all excess whitespace.
- **Plot aesthetics (matplotlib):**
  - Landscape aspect ratio (wider than tall) for line, scatter, and bar plots.
  - **Sharp rectangular bars** (no rounded corners).
  - Pure **black (`#000000`)** for primary text, axes, borders, and arrows (avoid washed-out gray primary text).
  - Faint dashed grid lines (`linestyle="--"`, low alpha) for readability.
  - **Curated color palette:** Primary `#483e8c` (deep purple), `#1b76d2` (academic blue), `#dc8969` (terracotta), plus `#2e7d32` or `#c62828` only when semantic highlight is needed.
  - **Clean round axis ticks:** Manually set ticks to round numbers (e.g., `0.0, 0.2, 0.4, 0.6, 0.8, 1.0` — never auto-generated `0.33, 0.71, 0.96`).
- **Tables:**
  - **No vertical lines** (booktabs style: top rule, mid rule, bottom rule only).
  - Captions below figures and tables (unless venue specifies otherwise).
  - Interleave figures and tables with varied chart types (bar, grouped bar, scatter, horizontal comparison) and reference every figure/table in the text.

---

## 5. Self-Review Checklist Before Finalizing

1. Can a reader understand the paper's core findings from the Abstract + Figures + Captions alone?
2. Are all claims backed by numbers, confidence intervals, or sensitivity checks without overclaiming?
3. Are all figures Arial/Helvetica, vector PDF, sharp bars, clean round ticks, and ZLab palette?
4. Are Related Work placed before Conclusion, paragraphs 5–8 lines, and AI clichés/dashes removed?
5. Are all references real and verified, and are failure cases/limitations explicitly shown?
