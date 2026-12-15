# 설계와 결정 이유

[REQ-001](../changes/REQ-001.md)의 요구사항과 완료 기준은 [요구사항 문서](requirements.md)에 있다. [설계 v1](design-v1.json)은 조정기에 제출할 수 있도록 원본 프로젝트와 동일한 작업 항목 형식으로 작성했다.

| 결정 | 이유 |
| --- | --- |
| 구현은 `src/normalize_labels.py`에 둔다. | 원본과 같은 소스 경로 구조를 사용한다. |
| 루트의 `normalize_labels.py`에서 함수와 CLI를 연결한다. | 기존 import와 실행 명령을 계속 지원한다. |
| `strip()`, `lower()`, `dict.fromkeys()`를 적용한다. | 양끝 공백 제거와 소문자 변환 후 첫 등장 순서대로 중복을 제거한다. |
| 별도의 프로젝트 ID를 사용한다. | 같은 요청 번호를 사용하더라도 조정기에서 Python과 PowerShell의 실행 기록을 각각 조회한다. |

## 신규 요청 처리

[Python 조정기](../loop.py)가 접수, 설계 승인, 재시도, 완료 기록을 관리한다. [Codex 호출 코드](../automation/agent.py)는 구조화한 설계와 구현 후보를 받고 [검증 코드](../automation/verify.py)는 승인한 입출력 사례에서 테스트를 생성한다. 소스와 테스트를 임시 폴더에서 함께 검사하고 통과한 파일만 반영한다. [CMD 실습 안내서](new-request-walkthrough.md)에서 실행 방법을 확인할 수 있다.

## 검증

CMD에서 프로젝트 폴더로 이동해 테스트와 CLI 예제를 실행한다.

```cmd
cd /d C:\DEV\label-practice-python
python -B -m unittest discover -s tests -v
python -B src/normalize_labels.py "  Beta " "ALPHA" " beta"
```
