# curriculum-competency-mapper

**Curriculum-as-Code** starter repository that transforms primary school English syllabus standards into auditable, machine-readable competency maps and analytic assessment rubrics.

---

## Why This Matters for L&D and EdOps

In most educational organizations, curriculum standards live in static PDFs, slide decks, or unmanaged spreadsheets. When a syllabus changes—or an accreditation audit arrives—teams spend weeks manually reconciling learning objectives, rubrics, and LMS tags.

`curriculum-competency-mapper` solves this by applying **Data Engineering governance** to **Instructional Systems Design**:

| Operational Challenge | How This Architecture Solves It |
|---|---|
| **Auditability & Accreditation** | Every competency unit is versioned in Git with line-level commit history, Pull Request sign-offs, and automated schema checks. |
| **Curriculum Transitions** | When standards are revised or renumbered, Git diffs immediately surface exact changes to objectives, Bloom levels, and rubric descriptors—preventing silent drift. |
| **LMS & Analytics Readiness** | Python validation compiles human-authored YAML into a clean, flat CSV export ready for LMS imports, item-bank tagging, or BI dashboards. |
| **Rubric Consistency** | Automated checks guarantee all four mastery tiers (`Emerging`, `Developing`, `Proficient`, `Exemplary`) map strictly to scores 1–4 across every grade. |

---

## Repository Architecture

1. **Authoring Layer (`data/competencies/`):** Instructional designers author one YAML file per Competency Unit—plain text, human-readable, and easy to review in Pull Requests.
2. **Governance Layer (`schemas/competency_unit.schema.yaml`):** A strict JSON Schema (Draft 2020-12) enforces ID patterns, grade boundaries, Revised Bloom's Taxonomy enums, and kebab-case `mastery_tags`.
3. **Validation & Export Layer (`scripts/validate_and_export.py`):** Blocks malformed entries, prevents duplicate `unit_id` collisions, and generates `exports/competency_summary.csv`.

---

## Quickstart

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Validate all competency files and generate the flat CSV report
python scripts/validate_and_export.py
