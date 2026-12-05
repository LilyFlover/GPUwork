# Public Exam Resource Search — UCAS GPU Architecture and Programming

- Date: 2026-12-05 (Asia/Shanghai)
- Request ID: GPU-EXAM-PUBLIC-RESOURCES-015
- Sender: ChatGPT / Huazai
- Status: First public search completed; report and source register updated.

## User request

Search the web for UCAS GPU Architecture and Programming final-exam materials, preferably original questions / past papers, while the local Qwen3.5-4B model downloads.

## Main findings

1. No verifiable complete historical UCAS GPU Architecture and Programming final exam paper or teacher answer key was found in this public search. This does not prove that private course-group or campus materials do not exist.
2. A direct teacher hint is confirmed in Zhao Di's Gitee project `NutShellGPUbackend/GuidanceHW2Basic.md` §4.1: `RTL_NUM_LANES=4` is described as matching the final exam's 4-lane hand-calculation question. This confirms the topic, not the complete question text or marking scheme.
3. `NutShellGPU/NutShellGPU_spec/03_NSM_SIMT核心微结构.md` §4.7 provides a matching 4-lane nested branch / SIMT Stack example, but it is a simulator test case, not an identified original exam question.
4. Located the 2025-fall student project [GPU-Tutor](https://github.com/Juneh01/GPU-Tutor), self-described as a project for the same UCAS course. It includes 8,140 processed Q&A records and several evaluation sets. The data are student-created/evaluation resources, not verified teacher originals.
5. GPU-Tutor's `docs/` folder contains 2025 course project 2 evaluation and assignment PDFs / presentation, not a final exam paper.
6. Other 2024 public student repos found are CUDA/Triton course assignments, not final exam papers.

## Dataset audit notes

- `data/test_dataset_base.json`: 105 records.
- `data/test_dataset_bonus.json`: 191 records.
- `data/test_ground_truth_base.json`: 100 records.
- `data/test_ground_truth_bonus.json`: 95 records.
- Same-name base and bonus test_dataset / test_ground_truth question sets have no exact prompt overlap; they are separate evaluation sets, not question/answer splits.
- `data/processed_dataset_converted.json`: 8,140 records.
- `data/doubao_generated.json`: 695 records. Thirteen chapter-wise `data/qna/doubao_bonus_*.json` files also total 695 and are exactly the same records; do not double-count.
- `generate_predictions_batch.py` uses each selected input record's own `output` as its ground_truth; `evaluate_local.py` computes ROUGE-L. This supports classifying the files as self-built model evaluation data rather than original exam questions.
- All such external student project data must be tagged `STUDENT_PROJECT`; explicitly Doubao-generated entries must retain their generated provenance. Teacher answer keys stay outside model corpus.

## Updated project documents

- `course_exam_2026/PUBLIC_EXAM_RESOURCE_REVIEW.md` — detailed findings, evidence boundary, dataset counts, file blob SHAs, filtering recommendations.
- `course_exam_2026/SOURCE_REGISTER.md` — GPU-Tutor and 2024 student assignment projects registered; added STUDENT_PROJECT provenance.
- `course_exam_2026/MATERIALS_INVENTORY.md` — source label extension and public student question bank inventory.
- `course_exam_2026/TASKBOOK.md` — Phase 3A public exam-resource screening.
- `course_exam_2026/PROGRESS.md` — progress and next actions updated.
- `PROJECT_STATUS.md` — high-level exam workstream update.

## Recommended next actions

1. Prioritize 4-lane SIMT hand calculation exercises derived from the teacher hint; label newly authored problems GENERATED, not TEACHER.
2. Sample and validate GPU-Tutor's base/bonus question sets against the current 2026 syllabus before importing any items; preserve source URL and file SHA.
3. Do not bulk-import all 8,140 Q&A records before deduplication, correctness review and scope filtering.
4. Continue looking for a genuine past paper only through public course sources or materials the user is authorized to share; do not infer that generic GPU exam papers belong to this course.

## Evidence boundary

This is a public web / public GitHub / public Gitee research pass. It does not access private class groups, campus LMS, private cloud drives or non-public exam files. No full past exam paper was acquired.
