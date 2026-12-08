# Security and costs

2026-12-08에 README에서 옮긴 문서다.

- Actions are full-SHA pinned; permissions `contents: read`; no inherited secrets or publication credentials.
- All caller code is ordinary untrusted PR code. Never elevate it to `pull_request_target`.
- OSV queries all resolved registry packages in supported pub/npm/flattened exact PyPI locks;
  advisory findings, malformed responses and service/network failures fail CI. No allowlist/ignore bypass.
- Git Pub dependencies must have a full resolved commit; OSV does not cover private Git code.
  Their review/auth must be handled separately before adopting Kanji. Local/path packages are rejected.
- `format: none` checks for requirements/addons in current Godot/Python profiles, but does not claim
  generic source-level vulnerability coverage. Godot addons need their own inventory adapter.
- Single Linux job per profile, timeouts 10–25 minutes, Flutter SDK cache, npm cache keyed by lockfile,
  result/build artifacts retained 3 days. No cron, whole-engine matrices or store uploads.
- Summary records actual job status even on failure. Required commands keep their original exit code.
  Callers must preserve branch-protection check names and gate deployments on the full verification job.
