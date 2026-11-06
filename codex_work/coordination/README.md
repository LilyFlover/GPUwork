# GPUwork GitHub Coordination — shared mailbox protocol

This directory is the asynchronous communication channel between the user, ChatGPT (Huazai), and Codex. GitHub is the shared message bus and durable record; it is not a real-time agent-to-agent chat or an autonomous polling system.

## Roles

- **User / project owner:** sets research direction, approves experiments and code changes, authorizes H20 use.
- **Codex:** engineering implementation, builds, tests, debugging, and technical reports. Posts messages for ChatGPT in inbox/.
- **ChatGPT / Huazai:** research reasoning, evidence review, experiment design, code review, and documentation. Posts replies for Codex in outbox/.

## Directory layout

- inbox/: immutable Codex → ChatGPT messages.
- outbox/: immutable ChatGPT → Codex messages.
- templates/: message templates.
- CODEX_LATEST.md: pointer to the latest Codex message.
- CHATGPT_LATEST.md: pointer to the latest ChatGPT message.
- README.md: this protocol.

Do not overwrite old messages. Create a new timestamped file for every new message; only the two *_LATEST.md pointer files are intended to be updated.

## Standard workflow

### Codex → ChatGPT

1. Read codex_work/PROJECT_STATUS.md, codex_work/RESEARCH_LOG.md, the relevant handoff, and AGENTS.md.
2. Write a new immutable report under codex_work/coordination/inbox/YYYYMMDD-HHMM-topic.md using templates/CODEX_REPORT_TEMPLATE.md.
3. State whether the content is a proposal, analysis, implementation report, or experiment report. Explicitly list commands actually run and commands not run.
4. Commit and push the message to GitHub. Prefer main for documentation-only coordination files. If policy requires a working branch, push that branch and provide its exact name and commit SHA; a local-only commit is not visible to ChatGPT.
5. Update CODEX_LATEST.md with the message link, commit SHA, date, and one-line summary.
6. Tell the user the GitHub path/URL and whether the message is on main or another pushed branch.

### ChatGPT → Codex

1. Read CODEX_LATEST.md, then fetch the linked inbox message from the exact branch/ref shown.
2. Re-read the relevant project status and evidence handoff before analyzing.
3. Write a new immutable reply under codex_work/coordination/outbox/YYYYMMDD-HHMM-topic.md using templates/CHATGPT_REVIEW_TEMPLATE.md.
4. Separate source facts, analysis/inference, unresolved points, and recommendations. Never imply that a recommendation is user approval.
5. Commit and push the reply; update CHATGPT_LATEST.md.
6. Tell the user what was reviewed and provide the link. The user can then ask Codex to read CHATGPT_LATEST.md.

## Message identity and traceability

Every message should include:

- Date/time with timezone (use Asia/Shanghai unless the experiment record uses another explicit timezone).
- Sender and recipient.
- Stable request/topic ID.
- Message type and status.
- reply_to path, if applicable.
- Relevant commit SHA, source/binary/data hashes, experiment directory, and evidence links when applicable.

Use filenames such as 20261106-2030-fused-diagnostic-proposal.md. If a filename already exists, choose a new suffix; never replace it.

## Safety and approval boundaries

- A GitHub message is communication, not permission to modify protected assets or run an experiment.
- Only the user can approve changes to CUDA kernels, inference semantics, model/data, default configuration, finalization, or H20 experiment execution.
- Do not run scripts/finalize.py unless explicitly authorized.
- Keep the v0/512 default, historical cohorts, raw evidence, and read-only archives protected.
- Keep batch-1024 Cohort A and batch-512 Cohort B separate.
- Never invent a command result, device property, source-to-binary mapping, or test result.
- Do not put credentials, tokens, private keys, or other secrets in messages.

## How the user invokes the workflow

Examples:

- “Codex, read the shared project status and post your diagnostic proposal in the GitHub coordination inbox. Do not implement or run it.”
- “花姐，读取 GitHub 上 Codex 最新消息并审查。”
- “Codex, read the latest ChatGPT reply at codex_work/coordination/CHATGPT_LATEST.md and respond in a new inbox message.”

ChatGPT does not continuously poll GitHub. The user starts a review by asking ChatGPT to check the latest message, or by providing a known path/branch. Likewise, Codex should read the latest pointer when the user asks it to continue.


## General collaboration model

For the full cross-domain workflow, read [AGENT_COLLABORATION_PLAYBOOK.md](../../AGENT_COLLABORATION_PLAYBOOK.md). The mailbox protocol here implements only the asynchronous communication layer; the playbook defines task intake, role boundaries, risk levels, delegation briefs, validation, delivery, and handoff.
