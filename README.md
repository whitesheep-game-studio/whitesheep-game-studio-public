# whitesheep-game-studio-public

WhiteSheep Game Studio의 공통 CI 기반이다. Flutter, Godot, 정적 웹, Python CLI 프로젝트가 같은 검증을 불러 쓰도록 재사용 워크플로와 보조 스크립트를 둔다. 공개 저장소이므로 범용 자동화, 예시, 설정만 있고, 제품 코드, 비공개 게임 데이터, 인증 정보는 두지 않는다.

## 기술 스택

| 구분 | 기술 | 쓰는 곳 |
|---|---|---|
| 엔진·언어 | Python, YAML | 보조 스크립트, 워크플로와 프로젝트 계약 |
| 주요 패키지 | PyYAML, polib | 계약과 워크플로 읽기, PO 번역 파일 검사 |
| 서버·외부 서비스 | OSV API | 의존성 취약점 조회 |
| 도구 | GitHub Actions, Ruff, actionlint | 재사용 워크플로, 린트, 워크플로 문법 검사 |

버전은 `requirements.txt`, `requirements-dev.txt`, `toolchain/`에 있다.

## 구성

| 경로 | 내용 |
|---|---|
| `.github/workflows/` | 스택별 재사용 워크플로(`reusable-flutter.yml`, `reusable-godot.yml`, `reusable-web.yml`, `reusable-python.yml`)와 이 저장소의 검증 |
| `workflow-templates/` | 호출하는 저장소가 복사해 쓰는 시작 워크플로 |
| `examples/` | 스택별 프로젝트 계약(`.ci/project.yml`) 예시 |
| `scripts/` | 검사 실행, 계약 읽기, 번역 리소스 검사, 의존성 감사, Godot 설치·export, 결과 기록 |
| `toolchain/` | Godot 엔진과 export 템플릿의 체크섬, 감사 도구 고정값 |
| `tests/` | 보조 스크립트 테스트 |

웹 검사에서 사용하는 Node.js 버전은 [웹 워크플로](.github/workflows/reusable-web.yml)의 `actions/setup-node` 단계에서 확인한다.

## 쓰는 법

호출하는 저장소는 `.ci/project.yml`에 스택, 검사 명령, 번역 리소스, 의존성 잠금 파일을 선언하고, `workflow-templates/`의 시작 워크플로로 재사용 워크플로를 부른다. 워크플로의 `uses`와 `automation-ref`에는 실제로 검증한 같은 커밋을 적는다.

- 계약 항목과 스택별 필수 검사: [Contract and profiles](docs/contract-and-profiles.md)
- 도입 순서와 정적 사이트 산출물 전달: [Publish and adopt](docs/adoption.md)
- 지원하는 번역 리소스 형식: [Locale format support](docs/locale-formats.md)

재사용 워크플로는 배포하지 않는다. 배포와 그 권한은 호출하는 저장소에 둔다.

## 검사

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/ruff check .                               # 린트
.venv/bin/python -m unittest discover -s tests -v    # 보조 스크립트 테스트
.venv/bin/python scripts/validate_workflows.py       # 액션 고정, 권한, 시작 워크플로 메타데이터
```

Windows에서는 `.venv/Scripts/`의 실행 파일을 쓰고 Git Bash를 `PATH`에 둔다. 심볼릭 링크를 만드는 테스트는 그 권한이 있어야 돈다. actionlint 실행과 그 밖의 조건은 [Local validation](docs/local-validation.md)에 있다. 이 검사는 스크립트와 워크플로 문법만 확인하며, 플랫폼 빌드는 실제 호출 저장소에서 확인한다.

## 문서

- [Contract and profiles](docs/contract-and-profiles.md): 프로젝트 계약, 스택별 검사와 빌드, 지원하지 않는 범위
- [Locale format support](docs/locale-formats.md): ARB, Godot CSV, PO, 웹 JSON 검사 규칙
- [Security and costs](docs/security-and-costs.md): 권한, 의존성 감사, 실행 비용 제한
- [Publish and adopt](docs/adoption.md): 도입 절차
- [Local validation](docs/local-validation.md): 로컬 검증과 Windows에서의 주의점
- [Node.js 보안 패치 확인](docs/security-node-20261113.md)
- [AI 협업](docs/ai-collaboration.md) · [작업 규칙](AGENTS.md)
- [README에서 옮긴 기록](docs/readme-history.md)
