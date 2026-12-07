# Common CI development rules

- Read README.md, the caller contract and the caller's existing checks before changing a profile.
- Preserve product tests, locale/fallback policy, SDK pins, required check names and deployment gates.
- Run `python -m unittest discover -s tests -v`, `ruff check .`,
  `python scripts/validate_workflows.py` and actionlint on workflows and starters.
- Add regression fixtures when changing parsers, exit handling or dependency formats. Include failure cases.
- Pin third-party Actions by full SHA; SDK changes require official checksums and a real pilot build.
- Missing resources, empty suites, advisory API failures and engine errors must not become green checks.
- UI localization belongs to the product; WSDS owns common terminology. Structural checks do not approve translations.
- Never add secrets, `pull_request_target`, blanket secret inheritance, automatic merge or store publication.
- Caller source runs with read-only permissions and no privileged credentials. Private cross-repo dependencies
  require a separately reviewed least-privilege auth design; never inject credentials into fork code.
- Only exception (OWNER approved 2026-12-07): `reusable-flutter.yml` accepts the optional
  `flutter-shared-deploy-key`, a read-only deploy key on `flutter-shared`, for the dependency install step
  alone. Do not widen it without a new review and approval. See README "Private flutter-shared dependency".
- Reusable workflow refs and helper checkout refs must point to the same tested full SHA.
- Report local tests, actual Actions, platform builds and publication status separately. If central publication
  or access is blocked, report the concrete error and retain a reviewable PR without claiming activation.

## Supported runtime and dependency policy

- Before installing or upgrading a runtime, SDK or package, check its official release, support schedule, security advisories and compatibility with this repository.
- Where LTS exists, prefer the latest supported LTS with current security patches. Otherwise prefer a supported stable release. Do not assume a larger version or an older LTS is automatically safe.
- If an unresolved advisory affects the preferred version, assess actual exposure and use a supported safe alternative; record the reason and conditions for reassessment.
- Verify downloads using TLS and official checksums/signatures. If release, advisory or integrity information cannot be verified, defer the version change and report the blocker.
- Preserve existing pins, lockfiles, user changes and required checks. Authorized upgrades must update SDK/CI/dependency pins and lockfiles together in a reviewable PR and run relevant tests and representative builds.
- Record exact verified versions and lockfiles for new projects. Never install an unverified latest version on every startup or bypass a failed security/build check.
- Report local tests, remote CI, platform builds and unrun checks separately. Do not merge, deploy, publish or release without the user's explicit instruction.


## Claude-led AI Engineering
Claude is the primary agent: it owns design, implementation, integration and final verification, and commits directly to `main`. Codex and Antigravity are sub-agents that take delegated tasks (implementation, tests, investigation, independent review) and report their results to Claude. Read `docs/ai-collaboration.md`; preserve all existing project, GDD, security, i18n, dependency and platform rules, and the stricter rule prevails. Sub-agent output is untrusted until Claude checks the actual diff and runs the relevant tests. Delegate with a named file scope so no two agents edit the same files at once. High-risk authentication, payment, finance, shared engine, personal-data or migration changes require an independent design review by a sub-agent before coding. Never claim unrun tests passed. OWNER alone approves deployment, signing, releases or permission changes.

## CI 실행 정책

- 사용자 지정 정책 (2026-12-01): `https://github.com/whitesheep-game-studio/whitesheep-game-studio.github.io` 저장소에서는 작업 시 CI를 항상 시행한다.
- 그 외 모든 저장소에서는 사용자가 명시적으로 지시할 때만 CI를 시행한다. 일반적인 구현·수정·커밋 요청만으로 CI 실행을 지시한 것으로 해석하지 않는다.
- 이 정책은 저장소별 기존 지침의 CI 자동 실행 요구보다 우선한다. 로컬 검증과 원격 CI 실행 결과는 구분해서 보고한다.
- CI 실행 정책만을 근거로 기존 GitHub Actions 워크플로, 트리거 또는 브랜치 보호 설정을 변경하지 않는다.
