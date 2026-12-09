# Codex 개발 에이전트 예제

Python 배송비 계산기에 무료 배송 조건을 추가하면서 Codex의 메인 에이전트가 여섯 역할을 조율하는 예제다.

**분석·설계 → 구현·빌드 → 테스트·실행 확인 → 코드 리뷰 → 배포 준비 검토**

빌드·실행·테스트가 실패하면 `debugger`가 원인을 조사한다. 담당 역할이 수정한 뒤 실패한 경우와 관련 회귀를 확인한다. 소스나 빌드 설정을 수정하면 산출물을 다시 빌드한다.

## 폴더 구조

```text
sw-agent-workflow-demo/
├── AGENTS.md                      # 위임 순서와 검증 명령
├── .codex/
│   └── agents/
│       ├── analyst_designer.toml  # 요구사항과 설계
│       ├── implementer.toml      # 구현·빌드와 결함 수정
│       ├── tester.toml           # 테스트와 산출물 실행 확인
│       ├── debugger.toml         # 실패 재현과 원인 분석
│       ├── reviewer.toml         # 구현과 테스트 변경 검토
│       └── deployer.toml         # 배포 준비 검토
├── build.py
├── requirements.txt
├── shipping.py
├── workflow_codex.py              # Codex App Server 연결
├── workflow_queue.py              # 요구사항과 실행 기록 저장
├── workflow_runner.py             # Codex 위임과 로컬 검증
├── workflow_ui.py                 # PyQt6 요구사항 목록과 진행 상태
└── tests/
    ├── test_shipping.py
    ├── test_workflow_queue.py
    └── test_workflow_runner.py
```

각 TOML 파일에서 `name`은 호출할 이름, `description`은 호출할 상황, `developer_instructions`는 작업 범위와 반환할 결과를 정의한다. `AGENTS.md`에는 역할 간 실행 순서와 전달할 정보를 적는다. 역할 파일에는 모델을 지정하지 않아 세션의 기본 선택을 따른다.

## 로컬에서 빌드하고 실행하기

처음 설정할 때 프로젝트 루트에서 `python -m venv .venv`를 실행한다. 배송비 계산기 자체는 Python 표준 라이브러리만 사용한다. PowerShell에서 각 명령이 성공한 뒤 다음 명령을 실행한다.

```powershell
Set-Location -LiteralPath 'C:\DEV\sw-agent-workflow-demo'
.\.venv\Scripts\python.exe -B build.py
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe dist/shipping.pyz 49999
```

`build.py`는 Python으로 실행할 수 있는 `dist/shipping.pyz`를 만든다. 마지막 명령의 초기 출력은 `3000`이다.

## PyQt 화면에서 요구사항 입력하기

기존 `.venv`에 PyQt6를 설치하고 실행한다. 로그인된 Codex CLI의 App Server가 각 서브에이전트의 시작과 완료 이벤트를 전달한다. 프로젝트 신뢰 설정을 묻는다면 먼저 터미널에서 `codex`를 열고 이 폴더를 검토한다.

```powershell
Set-Location -LiteralPath 'C:\DEV\sw-agent-workflow-demo'
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B workflow_ui.py
```

왼쪽 **새 요구사항** 입력창에 입력하고 **추가** 또는 Enter를 누르면 목록에 대기 항목이 생긴다. 빈 목록에서는 50,000원 이상 무료 배송 예시를 바로 추가할 수 있다.

- **작업 시작**을 누른 시점의 미완료 항목을 등록 순서로 처리한다. 다음 실행에서 완료 체크가 붙은 항목은 건너뛴다. 구현과 테스트 과정에서 `shipping.py`와 `tests/test_shipping.py`가 수정될 수 있다.
- 왼쪽 항목을 선택하면 오른쪽에서 단계별 체크와 그 항목의 실행 로그를 확인할 수 있다. 목록과 실행 기록은 프로젝트의 `.workflow-queue.json`에 저장된다.
- 기본 요청은 49,999원, 50,000원, 50,001원의 실제 실행 결과가 각각 3,000원, 0원, 0원인지 확인한다.
- 빌드·테스트·리뷰에 문제가 있으면 디버깅을 거쳐 한 차례 수정·재검증한다. 그래도 실패하면 그 항목의 체크는 비어 있고, 로그를 남긴 뒤 대기열을 멈춘다. 원인을 확인한 뒤 **작업 시작**으로 재시도할 수 있다. 실행을 마치면 새 요구사항 입력창으로 포커스가 돌아온다.

[Codex App Server](https://learn.chatgpt.com/docs/app-server) · [PyQt6 설치 안내](https://www.riverbankcomputing.com/software/pyqt/download)

## 에이전트로 기능 추가하기

Codex에서 이 폴더를 프로젝트로 열고 새 로컬 코딩 대화를 시작한다. 터미널에서는 이 폴더에서 `codex`를 실행한다. 프로젝트 신뢰 설정을 묻는다면 파일을 검토한 뒤 진행한다.

새 대화에 다음 요청을 입력한다.

```text
배송비 계산기에 50,000원 이상 무료 배송을 추가해줘.
50,000원 미만의 배송비와 기존 입력 오류 동작은 유지해줘.
AGENTS.md에 따라 서브에이전트에 위임해줘.
analyst_designer가 수용 기준을 정리하고 implementer가 구현·빌드해줘.
tester는 단위 테스트를 실행하고 빌드 산출물에서 49,999원, 50,000원,
50,001원의 출력과 잘못된 입력을 확인해줘.
검증이 실패하면 debugger의 조사 결과를 담당 역할에 넘겨 수정·재검증해줘.
reviewer에게 코드와 테스트를 검토하도록 맡기고, 필요한 수정과 확인까지 마치면
deployer에게 배포 준비 검토만 맡겨줘.
호출한 에이전트, 빌드 산출물, 실행·테스트 결과, 리뷰 결과와 배포 준비 상태를 알려줘.
```

디버깅 역할만 먼저 확인하려면 아래 요청을 별도 대화에서 초기 예제에 입력한다.

```text
debugger 서브에이전트를 호출해줘. 초기 예제를 빌드하고
AGENTS.md의 실행 명령에 50000을 입력해 출력이 0원이라는 가정으로 재현해줘.
실제 출력과 차이가 생긴 코드 위치, 수정 제안을 알려줘.
```

## 기존 프로젝트에 적용하기

1. `.codex/agents/`를 프로젝트 루트에 복사한다.
2. 기존 `AGENTS.md`에 위임 흐름을 합치고 실제 빌드·실행·테스트 명령을 적는다. API나 DB에 영향을 주는 변경이면 통합 테스트 명령도 지정한다.
3. 배포 역할에 기존 CI/CD 작업, 대상 환경, 배포 후 스모크 테스트 및 롤백 기준과 절차를 연결한다. 실제 배포 승인과 권한은 CI/CD와 배포 환경에서 관리한다. 서브에이전트는 메인 세션의 샌드박스 권한을 상속한다.

[Codex 서브에이전트 공식 문서](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [AGENTS.md 공식 문서](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
