# Bionic Network Path and First Qwen3.5-4B Download

- Date: 2026-12-05 (Asia/Shanghai)
- Request ID: GPU-EXAM-QWEN-DOWNLOAD-014
- Status: User selected first model; direct download link verified; user download not yet confirmed.

## User decision

Proceed with Qwen3.5-4B Q4_K_M as the first local deployment model. This is a deployment baseline, not a decision that Qwen wins the later cross-vendor exam comparison.

## Exact model artifact

- Repository: lmstudio-community/Qwen3.5-4B-GGUF
- Revision: e52a809eba94f740f51bdd80a73f189d06ac9347
- File: Qwen3.5-4B-Q4_K_M.gguf
- Size: 2,707,513,696 bytes (2.71 GB)
- SHA256: 25082a7dd3776cc3c741c6347d3bd04523f05796607b3fbc32fa3a25dfa1418c
- Pinned direct URL: https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF/resolve/e52a809eba94f740f51bdd80a73f189d06ac9347/Qwen3.5-4B-Q4_K_M.gguf

The pinned file page reports the exact file size and SHA256. It is a text-only GGUF; do not download the 676MB vision projector for this text-first exam prototype.

## Hong Kong IP / Bionic diagnosis

User says the current egress uses a Hong Kong IP and Chrome can open Hugging Face and LM Studio websites, while Bionic Explore shows Network connection failed / Hugging Face search failed.

- There is no evidence from current official Bionic documentation of a Hong Kong-specific regional block.
- Bionic's official docs describe local model discovery through Settings → Local Models → Explore, downloads, Library indexing, and choosing the local model in a Session. They do not state a Hong Kong restriction.
- Browser access to the Hub homepage does not prove model downloads work: Hugging Face documents that large model files redirect to separate Xet/CDN hostnames.
- Therefore first test the exact pinned file download in Chrome. If it succeeds, the browser route to the model artifact's storage/CDN works and the failure is more likely isolated to Bionic's app/catalog/runtime request path. If it fails, inspect the browser error and final redirected host before attributing cause.
- Do not claim that the IP is blocked or that Bionic is fully offline. Exact root cause remains unknown.

Official sources:
- Bionic local model flow: https://lmstudio.ai/docs/bionic/models/download-local-models
- Bionic Local / Cloud / Remote choices: https://lmstudio.ai/docs/bionic/models
- Hugging Face download and proxy/CDN requirements: https://huggingface.co/docs/hub/en/models-downloading
- Pinned file page: https://huggingface.co/lmstudio-community/Qwen3.5-4B-GGUF/blob/e52a809eba94f740f51bdd80a73f189d06ac9347/Qwen3.5-4B-Q4_K_M.gguf

## Next sequence

1. Download the pinned GGUF in Chrome to E:\AI\Models\Qwen3.5-4B-Q4_K_M.gguf (create the folder first if needed).
2. Verify with PowerShell Get-FileHash -Algorithm SHA256. Expected value above.
3. Open Bionic Settings → Local Models → Library and see whether the model is indexed. Bionic docs say Library lists indexed models, but do not document a manual arbitrary-GGUF import flow. Do not assume auto-import or move the file into a guessed directory.
4. Separately install CUDA llama.cpp (Windows) v2.86.0 from Bionic Settings → Runtime (632.06 MB in the user's screenshot). If it fails, capture the exact error; do not update driver blindly.
5. Select the downloaded model as Local in a new Session and begin at 4K context only after Bionic recognizes it and Runtime is installed.

## Current evidence boundary

- Browser can open Hugging Face and LM Studio: user-reported.
- Bionic Explore network error: user screenshot.
- Runtime list: user screenshot, 0 engines installed; CUDA v2.86.0 offered.
- Exact GGUF URL / size / SHA256: verified from the pinned Hugging Face file page.
- No local model download, hash check, Bionic import, Runtime install or inference has been performed.
