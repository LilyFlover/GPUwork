# Read-only GitHub sync observations, not Windows execution

Inspected sync branch tip: fe3d5cb9041972a6068a4860fa2ceee5f9584bce.

- tools/windows-sync/remote.py, Git blob cd4836168ea4df03335de520fb72071405eec1fd: SOURCE_PREFIXES at26–27 lacks diagnostics/; allowed() at64–75 requires those prefixes. Root/profile extensions alone do not admit the diagnostic subtree.
- tools/windows-sync/sync.py, Git blob19f44a6412ff7eeb04e6ccd853f9987bc0e794bf: ensure_repo fetches, fast-forwards and fixes manifest commit to upstream tip at184–194. PS wrapper exposes ExpectedBranch, not a source-commit pin.
- tools/windows-sync/gpu-sync.ps1, blob3b5f3bddb9303616e681e9dfcc86c8194dfbcdb4: invokes adjacent sync.py/remote.py; it is transport/archive orchestration, not a general remote build runner.
- Legacy reference also pulls upstream and rejects detached HEAD; no automatic workaround is authorized.
- Observed diagnostic GitHub tip before publishing this evidence:473f16262a150268a0caa1cdf5c1d2bf32dd6cac, while reviewed/tested source commit is657ddbceb54780c87ac49da7dedf53e5045807fc.

The actual E: drive tool/version, local clone status, SSH config/key and H20 are inaccessible here and were not inspected. These GitHub facts do not prove the user's installed script is identical or any real transfer failed. Check Windows locally; resolve the exact-commit/profile gate explicitly. Do not change tools, branches, manifest identities or source requirements automatically.

Source links:
https://github.com/LilyFlover/GPUwork/blob/fe3d5cb9041972a6068a4860fa2ceee5f9584bce/tools/windows-sync/remote.py#L26
https://github.com/LilyFlover/GPUwork/blob/fe3d5cb9041972a6068a4860fa2ceee5f9584bce/tools/windows-sync/sync.py#L184
