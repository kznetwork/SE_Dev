# 라벨 연습 Python 버전

Python 3.9 이상에서 표준 라이브러리만 사용합니다.
각 라벨의 양끝 공백을 제거하고 소문자로 바꾼 뒤 처음 등장한 순서대로 한 번씩 출력합니다.
내부 공백은 유지합니다. 공백만 있는 라벨과 빈 문자열은 하나의 빈 줄로 출력합니다.

[요구사항 및 완료 기준](docs/requirements.md)에서 입력 예시와 기대 결과, 관련 테스트를 확인할 수 있습니다.

개발 절차는 [프로젝트 작업 규칙](AGENTS.md), 구현 결정은 [설계](docs/design.md), 적용 결과는 [REQ-001 작업 기록](changes/REQ-001.md)에서 확인할 수 있습니다.

## 단계 요약 (v1)

라벨 CLI 개발 루프에서는 **설계와 검증 사례를 한 번에 승인**합니다. 승인 후에는 조정기가 테스트 결과에 따라 구현을 반복하고, 검증된 파일을 적용합니다.

| 구간 | 단계 | 사람 승인 |
|---|---|---|
| A 요구사항 접수 | 요청 등록(`submit`) → 요청 ID 발급 → 기존 코드·테스트·요구사항 확인 | — |
| A 설계·검증 계획 | 설계와 입력·기대 출력 제안 → 버전과 SHA-256 확인(`show`) → 필요 시 보완(`revise`) | ① 해당 버전의 설계와 검증 사례 확정(`approve`) |
| B 테스트·개발 | 승인 사례로 테스트 생성 → 임시 폴더에서 기존 구현 검증 → 실패 시 Codex가 수정 → 신규·기존 테스트 전체 재실행 | — |
| B 적용·결과 기록 | 전체 통과 → 작업 파일 변경 여부 확인 → 소스와 테스트 적용 → 해시 대조 → [작업 기록](changes/)에 완료 저장 | — |
| B 중단·재개 | 중단 사유 확인(`show`) → 일시적 장애 해결 후 재개(`resume`) 또는 요구사항 보완(`revise`) | 설계를 변경하면 새 버전 승인 |

기존 구현이 모든 테스트를 통과하면 코드 수정 단계를 건너뜁니다. 별도의 골든 마스터 승인과 리팩터링 단계는 현재 루프에 없으며, 결제와 앱 게시 절차는 라벨 CLI의 범위에 포함되지 않습니다.

[루프 엔지니어링 핵심 메커니즘](docs/Report/루프_엔지니어링_핵심_메커니즘.md)에서 전체 흐름도와 재시도·중단 기준을 확인할 수 있습니다.

## 신규 요구사항 자동화

CMD에서 아래 명령으로 개발 루프를 시작합니다. 로그인된 Codex CLI가 설계와 검증 사례를 제시합니다. 출력된 승인 명령을 실행하면 조정기가 테스트 생성, 구현, 검증, 실패 시 재시도와 기록을 진행합니다.

```cmd
cd /d C:\DEV\label-practice-python
python loop.py submit "라벨 CLI에 --sort 옵션을 추가해줘. 옵션을 주면 정규화와 중복 제거 후 오름차순으로 정렬하고 생략하면 첫 등장 순서를 유지해줘. Beta, ALPHA, beta 입력으로 두 경우를 검증해줘."
```

등록은 한 번이면 됩니다. [CMD 실습 안내서](docs/new-request-walkthrough.md)에서 승인과 결과 확인, 중단 시 재개 방법을 안내합니다. [검토 보고서](docs/Report/loop-review.md)에는 개발 과정과 검증 결과가 있습니다.

## 명령 프롬프트(CMD)에서 실행

```cmd
cd /d C:\DEV\label-practice-python
python src/normalize_labels.py "  Beta " "ALPHA" " beta"
```

```text
beta
alpha
```

하이픈으로 시작하는 라벨은 `python src/normalize_labels.py -- "-DEV"`처럼 전달합니다. 기존 `python normalize_labels.py` 명령도 사용할 수 있습니다.

## Python에서 사용

```python
from normalize_labels import normalize_labels

assert normalize_labels(["  Beta ", "ALPHA", " beta"]) == ["beta", "alpha"]
```

## 테스트

CMD에서 프로젝트 폴더로 이동해 다음 명령을 실행합니다.

```cmd
cd /d C:\DEV\label-practice-python
python -m unittest discover -s tests -v
```

## 실행 기록

가상 환경 `(.venv)`에서 기존 실행 명령으로 `beta`와 `alpha`가 출력되는 것을 확인했습니다. 테스트 모듈 이름을 `unitest`에서 `unittest`로 수정한 뒤 테스트 5개가 모두 통과했습니다.

```text
(.venv) C:\DEV\label-practice-python>python normalize_labels.py "  Beta " "ALPHA" " beta"
beta
alpha

(.venv) C:\DEV\label-practice-python>python -m unitest discover -s tests -v
C:\DEV\.venv\Scripts\python.exe: No module named unitest

(.venv) C:\DEV\label-practice-python>python -m unittest discover -s tests -v
test_blank_labels_are_kept_once (test_normalize_labels.NormalizeLabelsTests.test_blank_labels_are_kept_once) ... ok
test_cli_entry_points (test_normalize_labels.NormalizeLabelsTests.test_cli_entry_points) ... ok
test_empty_input (test_normalize_labels.NormalizeLabelsTests.test_empty_input) ... ok
test_original_order_case (test_normalize_labels.NormalizeLabelsTests.test_original_order_case) ... ok
test_preserves_internal_whitespace_and_punctuation (test_normalize_labels.NormalizeLabelsTests.test_preserves_internal_whitespace_and_punctuation) ... ok

----------------------------------------------------------------------
Ran 5 tests in 4.504s

OK
```
