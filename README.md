# RegSense — Agentic Compliance Engine

**SEBI Securities Market TechSprint @ GFF 2026 — RegTech Track**
*Agentic Compliance: From Regulatory Text to Operational Action*

RegSense turns unstructured SEBI circulars into structured, trackable, auditable
compliance obligations — closing the gap between when a rule is issued and when
it's actually acted on.

## The Problem

SEBI issues circulars continuously. Compliance teams manually read each one,
figure out what applies to their firm, and track proof of compliance in
spreadsheets. This is slow, inconsistent, and leaves no reliable audit trail —
particularly for smaller intermediaries without dedicated compliance staff.

## What This Does

1. **Extract** — reads a circular and pulls out every individual obligation
2. **Structure** — each obligation becomes a record: rule, applicable entity,
   deadline, evidence required, and a citation back to the source clause
3. **Track** — obligations become a checklist that teams can mark done/pending
   and attach evidence against
4. **Detect Change** — when an amended circular is issued, the system diffs it
   against the existing obligation set and flags what changed

## Repo Contents

| File | Purpose |
|---|---|
| `extract.py` | Standalone Python script — calls Claude to extract structured obligations from circular text, with optional change-detection against a previous extraction |
| `sample_circular.txt` | Sample SEBI-style circular for testing |
| `index.html` | Interactive prototype dashboard (checklist UI, status tracking, live extraction) |

## Running the Extraction Script

```bash
pip install anthropic
export ANTHROPIC_API_KEY=your_key_here

python extract.py sample_circular.txt
```

This prints each extracted obligation and saves them to `obligations.json`.

To test change detection against an amended circular:

```bash
python extract.py amended_circular.txt --diff obligations.json -o obligations_v2.json
```

## Interactive Prototype

Open `index.html` in a browser. It lets you paste a circular, extract
obligations live, track completion status, and see change detection when a
new version of a circular is loaded.

## Tech Stack

- **Extraction**: Claude API for structured obligation extraction from
  unstructured regulatory text
- **Backend** (planned for full build): Python (FastAPI)
- **Database** (planned): PostgreSQL — obligations, statuses, evidence, audit logs
- **Frontend**: React/HTML dashboard for the checklist view
- **Data source**: SEBI's public master circulars for stockbrokers and
  investment advisers

## Evaluation Alignment

- **Market impact** — reduces the lag between regulatory issuance and
  operational compliance action across intermediary categories
- **Feasibility** — built directly on SEBI's own public master circulars, no
  new data infrastructure needed to pilot
- **Scalability** — the same pipeline extends to any circular, any
  intermediary category
- **Traceability** — every extracted obligation carries a citation to its
  source clause, so nothing is inferred without a paper trail

## Team

MAGI VAISHNAVI S — EASWARI ENGINEERING COLLEGE
