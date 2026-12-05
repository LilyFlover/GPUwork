# LM Studio Bionic Selected for Local Exam Model Prototype

- Date: 2026-12-05 (Asia/Shanghai)
- Sender: ChatGPT / Huazai
- Request ID: GPU-EXAM-BIONIC-LOCAL-010
- Status: User has downloaded the Bionic installer. Installation, model download, Runtime setup and inference are not yet confirmed.

## Decision

User clarified that the downloaded application is **LM Studio Bionic**. This is valid for the project. Official LM Studio documentation describes Bionic as a separate app from traditional LM Studio, with Windows download support and local model inference powered by the LM Studio Runtime.

Do not ask the user to uninstall Bionic or download the traditional app immediately. Use Bionic first; consider traditional LM Studio only if low-level load controls or page-accurate document RAG are insufficient.

## Official Bionic behavior relevant to this project

- Local models run on the user's own device after download.
- Bionic also offers Cloud and Remote model choices. Exam mode must explicitly use **Local** only.
- Cloud inference requires internet, account sign-in and credits; it is out of scope for the offline exam assistant.
- Local model flow documented by LM Studio:
  - Settings → Local Models → Explore to find/download.
  - Settings → Local Models → Library to inspect downloaded models.
  - Select the downloaded model from the model picker in a Bionic Session.
- Bionic Work Projects target research, writing and document work; this can be tested as the first local document workflow. Its precise PDF page-citation quality is not assumed and must be measured.
- Traditional LM Studio is a separate application; official docs say it can coexist with Bionic. It is a fallback, not a required install at this stage.

Official references:
- https://lmstudio.ai/docs/bionic
- https://lmstudio.ai/docs/bionic/models
- https://lmstudio.ai/docs/bionic/models/download-local-models
- https://lmstudio.ai/download

## Hardware facts

User provided Windows PowerShell nvidia-smi output:
- NVIDIA GeForce RTX 3060 Laptop, 6144 MiB VRAM.
- Driver 546.30; nvidia-smi reports CUDA Version 12.3.
- Idle snapshot: 39 MiB / 6144 MiB, GPU Util 0%, P8, 10W / 88W, 55°C.
- WDDM process-level VRAM values show N/A.

The GPU is visible and mostly idle. This does not prove the Bionic llama.cpp Runtime will load successfully. If Bionic reports a driver/runtime mismatch, capture the exact Runtime name/version and error message; do not upgrade the NVIDIA driver or install CUDA Toolkit before review.

## Updated deployment procedure

1. Install and launch the already downloaded Bionic installer.
2. Open Settings → Runtime and inspect available llama.cpp Runtime versions / Windows NVIDIA options.
3. Open Settings → Local Models → Explore.
4. Search for Qwen3.5-4B; select GGUF Q4_K_M from lmstudio-community/Qwen3.5-4B-GGUF if offered.
5. Download only the first model. Do not download the comparison model yet.
6. In a new Session, select the downloaded model as Local, not Cloud or Remote.
7. Start with 4K context; test 8K only after confirming VRAM/RAM headroom.
8. Run the three basic smoke prompts and monitor nvidia-smi -l 1.
9. Test a Bionic Work Project with one knowledge note and one course PDF. Check exact filename/page references.
10. If page citations are unreliable or Bionic load controls are insufficient, evaluate traditional LM Studio Chat with Documents or a separate local page-indexed RAG tool.

## GitHub updates

- LOCAL_MODEL_QUICKSTART.md: rewritten for Bionic.
- TASKBOOK.md: current next steps now start with Bionic.
- PROGRESS.md: records installer downloaded; installation/model/inference remain pending.
- MODEL_UPDATE_POLICY.md: documents Local-only exam requirement and Bionic workflow.
- README.md: records Bionic as primary first trial.
- CHATGPT_LATEST.md: updated with current deployment instructions.

## Next user action

Install and launch Bionic. Then report:
- Bionic version shown in About (if available);
- whether Settings → Runtime is visible;
- the llama.cpp Runtime versions/options shown there.

Do not download several models or change the NVIDIA driver yet.

## Evidence boundary

This handoff is based on official Bionic documentation and the user's statement that the Bionic installer was downloaded, plus the user's actual nvidia-smi output. No local Bionic installation, Runtime selection, model download, model inference, or Windows filesystem inspection has been performed.
