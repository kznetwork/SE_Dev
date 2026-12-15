# 라벨 정규화 요구사항 및 완료 기준

[normalize_labels()](../src/normalize_labels.py)는 양끝 공백이나 대소문자만 다른 라벨을 같은 항목으로 처리합니다. 결과는 각 라벨이 처음 나온 순서대로 반환합니다.

## 요구사항

아래 체크 항목은 [REQ-001 작업 요청](../changes/REQ-001.md)의 완료 기준입니다. 각 입력에 대해 함수가 기대 결과와 같은 문자열 리스트를 반환하면 해당 기준을 충족합니다.

| ID | 요구사항 | 입력 | 기대 결과 |
| --- | --- | --- | --- |
| AC-001 | 라벨 양끝의 공백을 제거한다. | `["  beta "]` | `["beta"]` |
| AC-002 | 대문자를 소문자로 바꾼다. | `["ALPHA"]` | `["alpha"]` |
| AC-003 | 공백 제거와 소문자 변환 후 같은 라벨은 한 번만 남긴다. | `["  Beta ", " beta"]` | `["beta"]` |
| AC-004 | 각 라벨이 처음 나온 순서를 유지한다. | `["  Beta ", "ALPHA", " beta"]` | `["beta", "alpha"]` |
| AC-005 | 입력이 비어 있으면 빈 리스트를 반환한다. | `[]` | `[]` |
| AC-006 | 공백만 있는 라벨과 빈 문자열은 빈 문자열 하나로 남긴다. | `["A", " \t", "", "B", "\n"]` | `["a", "", "b"]` |
| AC-007 | 라벨 내부의 공백 개수와 문장부호를 유지한다. | `["  서울  DEV!\t", "서울  dev!", "서울 dev!"]` | `["서울  dev!", "서울 dev!"]` |

## 검증 방법

[테스트 코드](../tests/test_normalize_labels.py)에서 첫 네 가지 요구사항은 하나의 입력으로 함께 검증합니다.

| 요구사항 | 테스트 함수 |
| --- | --- |
| AC-001 ~ AC-004 | `test_original_order_case` |
| AC-005 | `test_empty_input` |
| AC-006 | `test_blank_labels_are_kept_once` |
| AC-007 | `test_preserves_internal_whitespace_and_punctuation` |

CMD에서 다음 명령으로 테스트를 실행합니다.

```cmd
cd /d C:\DEV\label-practice-python
python -m unittest discover -s tests -v
```
