# Bionic Runtime and Explore Network Diagnostic

- Date: 2026-12-05 (Asia/Shanghai)
- Request ID: GPU-EXAM-BIONIC-NET-011
- Status: Screenshot review complete; local network root cause not yet diagnosed.

## Screenshot findings

1. Bionic Settings → Runtime:
   - Installed packs: 0 engines, 0 frameworks.
   - Runtime selections: No compatible runtimes.
   - Additional engines:
     - Vulkan llama.cpp (Windows) v2.86.0, 21.76 MB
     - CUDA llama.cpp (Windows) v2.86.0, 632.06 MB
     - CPU llama.cpp (Windows) v2.86.0, 8.45 MB
   - Recommendation for RTX 3060 Laptop: use CUDA llama.cpp first; no need to download all three.

2. Bionic Local Models → Explore:
   - Selected staff pick shown: Qwen3.8 27B (not the intended Qwen3.5-4B).
   - Error: Network connection failed.
   - Download options: Loading download options...
   - Bottom status: Hugging Face search failed, showing matching staff picks only.
   - Do not download Qwen3.8 27B; it is not the project target and is too large for the laptop's 6 GB VRAM / ~14 GB RAM.

## Interpretation

The Bionic app's network request to the model catalog / Hugging Face is failing. This does not prove that all Windows networking is down. Official LM Studio offline documentation confirms that model search, model downloads and Runtime downloads require connectivity, while local inference and document RAG can run offline after all required files are present.

References:
- https://lmstudio.ai/docs/app/offline
- https://lmstudio.ai/docs/bionic/models/download-local-models
- https://lmstudio.ai/docs/bionic/models

## Safe next diagnostic

1. Ask user to test whether Chrome/Edge can open both https://huggingface.co and https://lmstudio.ai on the same PC.
2. If browser access also fails, troubleshoot network / DNS / VPN / firewall first.
3. If browser access works but Bionic fails, investigate app proxy inheritance. User has previously used Clash Verge Rev; if still in use, check that it is running, System Proxy is enabled, and rules do not direct Hugging Face / its download CDN / lmstudio.ai to a blocked direct route.
4. If needed, prepare a one-shot PowerShell launch with HTTP_PROXY / HTTPS_PROXY / NODE_USE_ENV_PROXY based on the actual Clash HTTP proxy port. Do not write persistent environment variables before testing.
5. Never recommend disabling TLS verification with NODE_TLS_REJECT_UNAUTHORIZED=0 or weakening system certificate validation.
6. Once network works, install only CUDA llama.cpp (Windows) v2.86.0 first, then search/download Qwen3.5-4B GGUF Q4_K_M.

## Updated files

- course_exam_2026/PROGRESS.md
- course_exam_2026/LOCAL_MODEL_QUICKSTART.md

## Evidence boundary

Only user-provided screenshots and official LM Studio documentation were used. No local network command was run; no runtime/model download was performed; the exact network root cause is unknown.
