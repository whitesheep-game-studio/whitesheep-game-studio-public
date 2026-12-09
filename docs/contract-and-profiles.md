# Contract and profiles

2026-12-08에 README에서 옮긴 문서다.

Each caller adds `.ci/project.yml`; see `examples/`. Required common fields:

- `version: 1`, `stack`, `directory`, `kind: application|library|tool`, `build`.
- `data.commands`: existing data validators, or `data.reason` for no additional product data.
- `i18n`: actual resources for applications; a justified `format: none` for tools/libraries without UI.
- `dependencies`: resolved lockfiles, or a justified dependency-free Godot/Python profile.
- `checks`: existing commands for Godot, web and Python; preserve their assertions and coverage.

| Profile | Required checks | Build |
|---|---|---|
| Flutter | exact .fvmrc, frozen pub, Dart format, analyze, test, data, ARB, OSV | Android debug for apps; none for libraries |
| Godot | .godot-version 4.6.3 or 4.7.2, SHA-512 engine/templates, existing import/parser/scene/boot checks, data, CSV/PO | unsigned Windows debug, actual preset and nonempty exe |
| Web | Node 26.13.1 LTS, npm ci, explicit existing build/lint/format/unit/browser/axe/HTML/Lighthouse commands, data, exported JSON locale dictionaries, OSV | existing static build; deployment stays in caller |
| Python | Python 3.15.2, Ruff E4/E7/E9/F, pinned requirements, existing tests/data, optional applicable locales, OSV | none for current CLI tools |

Current profiles do **not** implement iOS/macOS/Flutter desktop, Godot Android,
FastAPI/PostgreSQL/Docker or an all-platform tag release pipeline. Add a profile only
after actual project requirements and pilot validation. `prepare_release.py` prepares
local SHA-256 checksums/notes for existing artifacts; it publishes nothing.

Applications with missing locale resources or export/build configuration fail preflight.
Existing applications need actual UI-connected resource migration before adopting this contract.
Do not add fictitious resources simply to satisfy the validator.
