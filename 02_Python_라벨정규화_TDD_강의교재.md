# Python 라벨 정규화와 테스트 주도 개발

**CODING AGENT 실전** · Python 라벨 정규화와 TDD · 2일 16시간 · 32장

[원본 PowerPoint](02_Python_라벨정규화_TDD_강의교재.pptx)  ·  [수강생용 PDF](03_수강생용_강의교재.pdf)  ·  [실습 자료 ZIP](04_실습자료_예제와해설.zip)

## 목차

**1일차 · 요구사항을 테스트로 표현하기**

- [01. Python 라벨 정규화와 테스트 주도 개발](#slide-01)
- [02. 첫 줄은 beta일까요, alpha일까요?](#slide-02)
- [03. 실습 준비와 첫 실행](#slide-03)
- [04. 세 라벨이 두 개로 줄어드는 과정](#slide-04)
- [05. 중복을 먼저 없애면 무엇이 남을까요?](#slide-05)
- [06. 출력 0줄과 빈 줄 1개는 다릅니다](#slide-06)
- [07. 라벨 안쪽 공백은 몇 칸일까요?](#slide-07)
- [08. RED · 첫 번째 차이는 0번 항목에 있습니다](#slide-08)
- [09. 테스트 한 개에 입력과 기대값을 담습니다](#slide-09)
- [10. GREEN · 처음 본 값만 목록에 추가합니다](#slide-10)
- [11. 세 가지 경계 사례를 테스트로 추가합니다](#slide-11)
- [12. 회귀 실험 · 빈 문자열을 지우면 어떤 테스트가 깨질까요?](#slide-12)
- [13. 리팩터링 · 딕셔너리로 첫 등장 순서를 유지합니다](#slide-13)
- [14. 명령 두 개가 같은 함수를 호출합니다](#slide-14)
- [15. 하이픈으로 시작하는 라벨을 전달하려면?](#slide-15)
- [16. 완료 기준 7개를 테스트 5개로 확인하는 방법](#slide-16)

**2일차 · Codex 설계 검토와 기능 확장**

- [17. 기존 동작을 지키며 정렬 옵션 추가하기](#slide-17)
- [18. 같은 입력에서 --sort로 출력 순서 바꾸기](#slide-18)
- [19. 정렬 설계를 검토할 때 필요한 세 가지 사례](#slide-19)
- [20. 설계 검토 실습](#slide-20)
- [21. 오프라인에서 설계 승인과 검증을 연습합니다](#slide-21)
- [22. 첫 검증은 왜 실패하고 두 번째는 통과했을까요?](#slide-22)
- [23. 선택 실습 · Codex에 정렬 기능을 요청합니다](#slide-23)
- [24. 설계와 검증 사례를 읽고 승인 여부를 결정합니다](#slide-24)
- [25. 중단 사유에 따라 다음 명령이 달라집니다](#slide-25)
- [26. 완료 기록과 실제 출력을 대조합니다](#slide-26)
- [27. 평가 과제 · 빈 라벨을 선택적으로 제외하세요](#slide-27)
- [28. 옵션 두 개로 달라지는 출력 네 가지](#slide-28)
- [29. 빈 줄을 놓치지 않으려면 출력을 어떻게 읽을까요?](#slide-29)
- [30. 해설 · 정규화가 끝난 뒤 빈 값을 거릅니다](#slide-30)
- [31. 추가 테스트로 확인할 네 가지 경계 사례](#slide-31)
- [32. 동료에게 첫 실패와 수정 근거를 설명하세요](#slide-32)

---

<a id="slide-01"></a>

## 1일차 · 요구사항을 테스트로 표현하기

### 01. Python 라벨 정규화와 테스트 주도 개발

`beta`

> `“  Beta ”`와 `“ beta”`가 같은 라벨이라면, 어떤 순서로 출력해야 할까요?

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

첫날에는 세 개의 입력에서 시작합니다. 강의 전에 실습 ZIP을 풀고 `day1`에서 첫 테스트가 실패하는지 확인합니다. 답을 보여 주기 전에 각자 첫 줄에 나올 라벨을 적도록 합니다.

**참고 자료**  
`label-practice-python/README.md`, `docs/requirements.md`

</details>

---

<a id="slide-02"></a>

### 02. 첫 줄은 beta일까요, alpha일까요?

**1일차 1교시**

입력은 `["  Beta ", "ALPHA", " beta"]`입니다. 양끝 공백을 지우고 소문자로 바꾼 뒤 중복을 없앱니다.

#### 예상 결과 A

**beta가 먼저 나옵니다.**

```text
beta
alpha
```

처음 만난 라벨부터 출력합니다.

#### 예상 결과 B

**alpha가 먼저 나옵니다.**

```text
alpha
beta
```

알파벳 순서대로 출력합니다.

> **기록지 01**  
> 어느 결과를 선택했나요? 그 결과가 나오려면 어떤 순서 규칙이 필요한지 적으세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

각자 답을 선택한 다음 옆 사람과 비교합니다. 기본 동작은 첫 등장 순서를 보존하는 A입니다. B도 자연스러운 요구일 수 있으므로 둘째 날의 정렬 옵션과 연결합니다. 한 가지 요구 문장이 빠지면 서로 다른 구현이 나올 수 있다는 점이 핵심입니다.

**참고 자료**  
`docs/requirements.md` `AC-001~004`

</details>

---

<a id="slide-03"></a>

### 03. 실습 준비와 첫 실행

**1일차 1교시**

ZIP 안의 label-lab-v2 폴더를 C 드라이브의 DEV 폴더에 풉니다.

#### Windows 명령 프롬프트(CMD)

```bat
cd /d C:\DEV\label-lab-v2\day1
set PYTHONUTF8=1
python --version

python -B -m unittest -v
python -B example_inputs.py
```

#### 어디를 보면 될까요?

Python 3.9 이상을 사용합니다.

`unittest`가 `test_order`를 실행합니다. 시작 코드에서는 1개가 실패합니다.

예제 프로그램으로 공백과 빈 문자열이 어떻게 남아 있는지 확인합니다.

> 실패 로그는 그대로 두세요. 8쪽에서 실제값과 기대값을 한 줄씩 대조합니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

실습에는 표준 라이브러리만 필요합니다. 첫 테스트와 예제 실행의 목적을 구별합니다. 테스트는 정답을 자동으로 비교하고, `example_inputs.py`는 입력과 실제 결과를 repr로 표시합니다. `Ran 0 tests`가 나오면 dir로 `test_labels.py`가 있는 폴더인지 확인합니다.

**참고 자료**  
실습 자료 `README.md`, `day1/test_labels.py`, `day1/example_inputs.py`

</details>

---

<a id="slide-04"></a>

### 04. 세 라벨이 두 개로 줄어드는 과정

**1일차 2교시**

양끝 공백과 대소문자 차이를 먼저 없애면 어떤 두 값이 같은지 알 수 있습니다.

| 처리 단계 | 목록의 값 | 완료 기준 |
| --- | --- | --- |
| 처음 입력 | `["  Beta ", "ALPHA", " beta"]` | 세 항목을 순서대로 읽습니다. |
| 양끝 공백 제거 | `["Beta", "ALPHA", "beta"]` | `AC-001` · `strip()` |
| 소문자 변환 | `["beta", "alpha", "beta"]` | `AC-002` · `lower()` |
| 중복 제거 | `["beta", "alpha"]` | `AC-003`과 `AC-004` · 첫 등장 순서 |

> 첫 번째 beta는 남고 마지막 beta만 빠집니다. alpha의 위치도 그대로입니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

각 줄을 보여 주면서 이번 단계에서 바뀐 항목을 묻습니다. 완료 기준은 어떤 입력에 어떤 결과를 기대하는지 검증 가능한 형태로 기록한 조건입니다. 이 표는 동작 설명용이며 실제 구현이 중간 목록을 모두 만들 필요는 없습니다.

**참고 자료**  
`docs/requirements.md` `AC-001~004`, `src/normalize_labels.py`

</details>

---

<a id="slide-05"></a>

### 05. 중복을 먼저 없애면 무엇이 남을까요?

**1일차 2교시**

입력은 `[" Beta ", "beta"]`입니다. 두 항목이 같아지는 시점에 주목하세요.

#### 방법 A · 원본끼리 비교

**결과는 `["beta", "beta"]`입니다.**

처음 두 문자열은 서로 다릅니다. 중복 검사를 해도 둘 다 남습니다.

나중에 소문자로 바꾸면 같은 값이 두 번 나타납니다.

#### 방법 B · 정리한 값끼리 비교

**결과는 `["beta"]`입니다.**

양끝 공백을 지우고 소문자로 바꾸면 두 항목 모두 beta가 됩니다.

먼저 나온 값 하나만 남깁니다.

> `AC-003`을 검증하려면 처음에는 달라 보이지만 정규화한 뒤 같아지는 입력이 필요합니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

두 사람이 서로 다른 처리 순서를 맡아 중간값을 써 보게 합니다. `['beta', 'beta']`처럼 처음부터 같은 입력만 쓰면 잘못된 순서도 테스트를 통과합니다. 대소문자만 다른 경우와 공백만 다른 경우를 한 개씩 더 만들게 합니다.

**참고 자료**  
`docs/requirements.md` `AC-003`, `docs/design.md`

</details>

---

<a id="slide-06"></a>

### 06. 출력 0줄과 빈 줄 1개는 다릅니다

**1일차 3교시**

목록에 항목이 몇 개 들어 있는지와 각 항목의 길이를 따로 보세요.

#### `AC-005` · 입력 항목이 없음

**입력 `[]`**

반환값은 `[]`입니다. 출력할 항목이 없어 0줄입니다.

표준 출력의 문자열은 `''`입니다.

#### `AC-006` · 공백 라벨이 있음

**입력 `["   ", ""]`**

반환값은 `[""]`입니다. 빈 문자열 하나를 출력해 1줄입니다.

표준 출력에는 줄바꿈 하나가 남습니다.

> **기록지 02**  
> 출력 전체에 `strip()`을 적용하면 두 경우를 구분할 수 있을까요?

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

Python에서 텍스트 모드로 읽은 표준 출력을 기준으로 설명합니다. `''.splitlines()`는 `[]`, `'\n'.splitlines()`는 `['']`입니다. 표준 출력 전체를 잘라 내면 의미 있는 빈 줄이 사라집니다. `AC-006`을 지키려면 빈 문자열도 첫 등장 위치에 보존해야 합니다.

**참고 자료**  
`docs/requirements.md` `AC-005~006`, `src/normalize_labels.py`, `automation/verify.py`

</details>

---

<a id="slide-07"></a>

### 07. 라벨 안쪽 공백은 몇 칸일까요?

**1일차 3교시**

`AC-007`은 양끝의 공백만 없애고 안쪽 공백의 개수와 문장부호를 유지합니다.

#### Python · 입력 세 개

```python
labels = [
  "  서울  DEV!\t",
  "서울  dev!",
  "서울 dev!",
]

# 기대 결과
["서울  dev!", "서울 dev!"]
```

#### 같은 값과 다른 값

첫째와 둘째 라벨의 내부 공백은 두 칸입니다. 정규화하면 같아집니다.

셋째 라벨은 공백이 한 칸이라 별도 항목으로 남습니다.

느낌표는 두 항목에 모두 남습니다.

> **실험**  
> 공백을 기준으로 나눈 뒤 한 칸으로 다시 합치면 어떤 정보가 사라질까요?

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

첫 입력 마지막의 `\t`는 실제 탭 문자입니다. 칠판에 내부 공백을 두 칸과 한 칸으로 표시합니다. ' '.join(label.split())을 쓰면 두 종류가 같은 값이 됩니다. 첫날 테스트 파일에 정확한 공백 수를 복사하도록 안내합니다.

**참고 자료**  
`docs/requirements.md` `AC-007`, `tests/test_normalize_labels.py`

</details>

---

<a id="slide-08"></a>

### 08. RED · 첫 번째 차이는 0번 항목에 있습니다

**1일차 4교시**

`day1`의 시작 함수는 입력 목록을 그대로 복사합니다. `test_order`의 출력에서 차이를 찾습니다.

#### `unittest` · 실패 로그 발췌

```text
First differing element 0:
'  Beta '
'beta'

- ['  Beta ', 'ALPHA', ' beta']
+ ['beta', 'alpha']

FAILED (failures=1)
```

#### 기대값과 실제값

실제 목록에는 공백과 대문자가 남아 있습니다. 항목은 세 개입니다.

기대 목록에서는 같은 라벨이 합쳐져 두 개만 남습니다.

먼저 첫 문자열의 차이를 설명하세요.

> **기록지 03**  
> 테스트 이름, 실제값과 기대값, 실패를 일으킨 코드 한 줄을 적으세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

`test_order`에서 self.assertEqual의 첫 인자가 실제 반환값이므로 빼기 기호가 있는 쪽이 현재 값입니다. 실행 자체가 안 되는 모듈 오류나 구문 오류는 먼저 해결합니다. 이 실패가 필요한 기능과 관련이 있는지 말로 설명하게 합니다.

**참고 자료**  
실습 자료 `day1/normalize_labels.py`, `day1/test_labels.py` 실행 결과

</details>

---

<a id="slide-09"></a>

### 09. 테스트 한 개에 입력과 기대값을 담습니다

**1일차 4교시**

`day1/test_labels.py`의 `test_order`를 준비, 실행, 확인으로 나누어 읽습니다.

#### Python · 같은 검사를 풀어 쓴 예

```python
def test_order(self):
  # Given
  labels = ["  Beta ", "ALPHA", " beta"]
  # When
  actual = normalize_labels(labels)
  # Then
  expected = ["beta", "alpha"]
  self.assertEqual(actual, expected)
```

#### 이 테스트가 잡는 실수

공백을 그대로 두거나 대문자를 남기면 값이 달라집니다.

중복을 남기면 길이가 달라집니다.

항상 정렬하면 첫 항목이 달라집니다.

> 아직 확인하지 못한 동작을 찾아보세요. 공백만 있는 라벨도 이 테스트에 들어 있나요?

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

메서드의 위치는 `LabelTests` 클래스 내부입니다. 슬라이드는 읽기 쉽게 메서드의 공통 들여쓰기를 생략했습니다. 같은 이름의 테스트를 또 만들 필요가 없습니다. 요구를 확인하기 위해 입력은 유지하고 구현을 변경합니다.

**참고 자료**  
실습 자료 `day1/test_labels.py`, `docs/requirements.md` `AC-001~004`

</details>

---

<a id="slide-10"></a>

### 10. GREEN · 처음 본 값만 목록에 추가합니다

**1일차 5교시**

`day1/normalize_labels.py`의 함수만 고칩니다. 테스트의 입력과 기대값은 그대로 둡니다.

#### Python · 반복문으로 구현

```python
def normalize_labels(labels):
  result = []
  for label in labels:
    key = label.strip().lower()
    if key not in result:
      result.append(key)
  return result
```

#### 한 번씩 따라가기

첫 번째 beta를 추가합니다.

alpha를 그 뒤에 넣습니다.

세 번째 값도 beta입니다. 이미 있으므로 그냥 지나갑니다.

> **다시 실행**  
> `python -B -m unittest -v`  
> `test_order`가 통과하는지 확인하세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

기대하는 첫 결과는 Ran 1 test와 OK입니다. `result`를 매 반복마다 칠판에 써 봅니다. `return`이 for 안에 들어가면 첫 항목만 남습니다. 테스트 한 개가 통과해도 다른 요구사항은 별도 검증이 필요합니다.

**참고 자료**  
실습용 반복문 예시, `day1/test_labels.py`

</details>

---

<a id="slide-11"></a>

### 11. 세 가지 경계 사례를 테스트로 추가합니다

**1일차 6교시**

`day1/test_labels.py`의 `LabelTests` 안에 다음 세 메서드를 추가합니다.

| 메서드 | 입력 목록 | 기대 목록 |
| --- | --- | --- |
| `test_empty` | `[]` | `[]` |
| `test_blank` | `["A", " \t", "", "B", "\n"]` | `["a", "", "b"]` |
| `test_inside` | `["  서울  DEV!\t", "서울  dev!", "서울 dev!"]` | `["서울  dev!", "서울 dev!"]` |

> 기존 `test_order`를 포함해 메서드가 4개여야 합니다. 실행 결과에서 테스트 수까지 확인하세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

모든 메서드는 같은 클래스 안에 공백 두 칸을 두고 작성합니다. self.assertEqual(`normalize_labels`(labels), expected)를 반복해서 써도 됩니다. 빈 문자열을 a와 b 사이에 두는 이유는 그 위치도 검증하기 위해서입니다. 정답은 `answers/day1/test_labels.py`에서 확인할 수 있습니다.

**참고 자료**  
실습 자료 `answers/day1/test_labels.py`, `docs/requirements.md` `AC-005~007`

</details>

---

<a id="slide-12"></a>

### 12. 회귀 실험 · 빈 문자열을 지우면 어떤 테스트가 깨질까요?

**1일차 6교시**

4개가 모두 통과한 뒤 반복문의 조건을 잠시 바꾸고 결과를 예측합니다.

#### Python · 바꿀 조건 한 줄

```python
# 원래 조건
if key not in result:

# 실험용 조건
if key and key not in result:

# test_blank의 기대값
["a", "", "b"]
```

#### 확인할 사항

빈 문자열은 조건식에서 거짓입니다. 실험용 조건은 빈 값을 추가하지 않습니다.

실제 목록에서 무엇이 빠졌나요?

원래 조건을 복구한 뒤 4개가 다시 통과하는지 확인하세요.

> **기록지 04**  
> 테스트 이름과 빠진 항목을 적고, 첫 실패와 회귀 실패가 어떻게 다른지 설명하세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

두 if 문을 함께 붙이지 않고 기존 조건 한 줄만 교체합니다. 정답은 `test_blank` 한 개가 실패하고 실제값은 `['a', 'b']`입니다. `test_empty`는 빈 목록을 입력해 반복문에 진입하지 않으므로 통과합니다. 반드시 정상 코드로 복구한 뒤 다음 실습으로 넘어갑니다.

**참고 자료**  
실습 자료 `day1/normalize_labels.py`, `answers/day1/test_labels.py`

</details>

---

<a id="slide-13"></a>

### 13. 리팩터링 · 딕셔너리로 첫 등장 순서를 유지합니다

**1일차 6교시**

같은 결과를 내도록 반복문을 정리합니다. 변경 전후에 같은 4개 테스트를 사용합니다.

#### Python · 함수 교체 예시

```python
def normalize_labels(labels):
  keys = (
    label.strip().lower()
    for label in labels
  )
  return list(dict.fromkeys(keys))
```

#### 순서가 유지되는 이유

딕셔너리는 키를 처음 넣은 순서를 기억합니다. 같은 키가 다시 나와도 처음 자리가 바뀌지 않습니다.

빈 문자열도 키가 될 수 있습니다.

> 변경 전후에 `python -B -m unittest -v` 를 실행하세요. 값뿐 아니라 순서도 같아야 합니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

표현을 바꾸는 동안 요구사항은 변경하지 않습니다. `set`만으로 순서 보존을 약속할 수 있는지 토론합니다. 정렬은 별도 요구라는 점도 확인합니다. 실제 `src` 모듈은 같은 제너레이터 표현식을 dict.fromkeys에 바로 전달합니다.

**참고 자료**  
`src/normalize_labels.py`, `docs/design.md`, 실습 자료 answers/`day1`

</details>

---

<a id="slide-14"></a>

### 14. 명령 두 개가 같은 함수를 호출합니다

**1일차 7교시**

`day2`에는 프로젝트의 초기 버전이 들어 있습니다. 두 경로의 출력을 직접 비교합니다.

#### Windows CMD

```bat
cd /d C:\DEV\label-lab-v2\day2

python -B normalize_labels.py ^
  "  Beta " "ALPHA" " beta"

python -B src/normalize_labels.py ^
  "  Beta " "ALPHA" " beta"
```

#### 공통 출력

```text
beta
alpha
```

루트 파일은 `src` 모듈에서 `main`과 `normalize_labels`를 가져옵니다. 두 명령은 같은 구현을 사용합니다.

> **기록지 05**  
> CMD에서 ^는 다음 줄로 명령을 잇습니다. `README.md`에는 한 줄 명령도 있습니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

2일차 폴더로 이동하므로 첫날에 작성한 구현과 파일이 달라집니다. CMD에서는 ^ 뒤에 공백을 붙이지 않습니다. 루트와 `src` 두 스크립트가 같은 결과를 내는지 직접 확인합니다. 인터페이스가 둘이라고 구현도 둘인 것은 아닙니다.

**참고 자료**  
`normalize_labels.py`, `src/normalize_labels.py`, `tests/test_normalize_labels.py`

</details>

---

<a id="slide-15"></a>

### 15. 하이픈으로 시작하는 라벨을 전달하려면?

**1일차 7교시**

아래 명령은 모두 `day2` 폴더의 Windows CMD에서 실행합니다.

#### 입력 1 · 옵션처럼 보이는 값

```bat
python normalize_labels.py -DEV
```

인자 분석기가 `-DEV`를 옵션으로 읽습니다. 정의되지 않은 옵션이라는 오류가 납니다.

#### 입력 2 · 옵션 해석 종료

```bat
python normalize_labels.py -- -DEV
```

단독으로 쓴 `--` 뒤의 값은 라벨입니다.

출력은 `-dev` 한 줄입니다.

> **예측**  
> `--` 뒤에 `--SORT`를 넣으면 정렬이 실행될까요, 아니면 라벨 한 개가 출력될까요?

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

정답은 `--sort`라는 라벨 한 개입니다. 큰따옴표로 묶어도 선행 하이픈의 의미가 자동으로 사라지지 않습니다. CMD에서 따옴표가 공백을 묶는 역할과 `--`가 옵션 해석을 끝내는 역할을 구별합니다. 둘째 날 추가 테스트에서 이 사례를 다시 실행합니다.

**참고 자료**  
`README.md`, `src/normalize_labels.py`의 argparse 설정

</details>

---

<a id="slide-16"></a>

### 16. 완료 기준 7개를 테스트 5개로 확인하는 방법

**1일차 8교시**

`day2`의 함수 테스트 4개가 일곱 기준을 다룹니다. 나머지 한 개는 두 실행 경로를 검사합니다.

| 검증 범위 | 테스트 메서드 | 확인할 결과 |
| --- | --- | --- |
| `AC-001~004` | `test_original_order_case` | 양끝 공백, 소문자, 중복, 순서 |
| `AC-005` | `test_empty_input` | 입력이 없으면 빈 목록 |
| `AC-006` | `test_blank_labels_are_kept_once` | 빈 문자열은 한 번만 유지 |
| `AC-007` | `test_preserves_internal_whitespace_and_punctuation` | 내부 공백과 문장부호 보존 |
| 두 실행 경로 | `test_cli_entry_points` | 두 경로 모두 beta, alpha 순서 |

> **1일차 마무리**  
> `python -B -m unittest discover -s tests -v`  
> 초기 프로젝트에서 5개가 통과합니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

같은 테스트 한 개가 여러 완료 기준을 확인할 수 있습니다. 반대로 한 메서드 안의 하위 테스트는 여러 번 실행돼도 메서드 수에는 한 번으로 잡힙니다. 첫날 작성한 4개, `day2`의 5개와 조정기용 automation 테스트를 구분합니다.

**참고 자료**  
`docs/requirements.md`, `tests/test_normalize_labels.py`

</details>

---

<a id="slide-17"></a>

## 2일차 · Codex 설계 검토와 기능 확장

### 17. 기존 동작을 지키며 정렬 옵션 추가하기

`--sort`

> 정렬을 요청한 사용자와 기존 사용자가 각각 어떤 결과를 받아야 할까요?

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

첫날 2쪽에서 선택했던 두 출력을 다시 떠올리게 합니다. 이제 두 답이 모두 필요한 상황입니다. 두 번째 날에는 설계와 기대 출력을 먼저 검토하고, 모의 실행과 평가 과제를 분리해서 진행합니다. 온라인 실습은 선택 사항입니다.

**참고 자료**  
실습 자료 `README.md`, `day2/offline.py`

</details>

---

<a id="slide-18"></a>

### 18. 같은 입력에서 `--sort`로 출력 순서 바꾸기

**2일차 1교시**

`python normalize_labels.py` 뒤에 아래 인자를 붙입니다. 새 기능을 구현하면 다음처럼 출력됩니다.

#### 기본 동작 · 첫 등장 순서

`Beta ALPHA beta`

```text
beta
alpha
```

#### `--sort` 사용 · 오름차순

`--sort Beta ALPHA beta`

```text
alpha
beta
```

> 두 경우 모두 beta가 한 번만 나옵니다. 정렬 여부와 중복 제거 여부를 따로 확인하세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

옵션의 유무만 바꾸어 출력 순서를 비교합니다. `day2` 시작 코드에서는 오른쪽 명령이 아직 실패합니다. 처음부터 정렬된 라벨만 쓰면 언제나 정렬하는 구현도 테스트를 통과한다는 점을 짚습니다.

**참고 자료**  
`README.md`의 신규 요구사항 자동화, 실습 자료 `day2/offline.py`

</details>

---

<a id="slide-19"></a>

### 19. 정렬 설계를 검토할 때 필요한 세 가지 사례

**2일차 2교시**

각 행에서 명령줄 인자와 출력할 줄을 짝지어 봅니다. 빈 문자열도 한 줄로 셉니다.

| 검증할 동작 | 명령줄 인자 목록 | 기대 출력 목록 |
| --- | --- | --- |
| 오름차순 | `["--sort", "Beta", "ALPHA", "beta"]` | `["alpha", "beta"]` |
| 기본 순서 | `["Beta", "ALPHA", "beta"]` | `["beta", "alpha"]` |
| 빈 줄 보존 | `["--sort", " B ", "", "b"]` | `["", "b"]` |

> 마지막 사례에서는 첫 줄이 비어 있고 둘째 줄에 b가 나옵니다. 빈 줄이 사라지면 어떤 기준을 어기나요?

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

세 번째 사례의 정답은 `AC-006`입니다. 두 b는 정규화하면 같아집니다. 빈 문자열은 한 번 남고 오름차순 정렬 후 맨 앞에 위치합니다. 세 사례는 오프라인 실습에 고정된 예시입니다. 실제 모델은 다른 사례를 제안할 수 있습니다.

**참고 자료**  
실습 자료 `day2/offline.py`의 CASES, `docs/requirements.md` `AC-006`

</details>

---

<a id="slide-20"></a>

### 20. 설계 검토 실습

**2일차 2교시**

한 팀이 “중복을 없앤 뒤 항상 정렬한다”라는 설계를 제안했습니다.

**이 설계의 문제를 보여 줄 가장 짧은 입력은 무엇일까요?**

> **기록지 06**  
> 옵션을 생략하고, 기대 출력과 제안한 설계의 출력을 나란히 적으세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

먼저 1분 동안 각자 반례를 적게 합니다. 예를 들어 옵션 없이 b a를 주면 기대값은 `['b', 'a']`이고 제안한 설계는 `['a', 'b']`를 출력합니다. 라벨이 하나뿐이면 순서가 달라질 수 없습니다. 기본 동작을 지키도록 설계 문장을 다시 작성하게 합니다.

**참고 자료**  
실습 자료 `worksheet.md` 06, `answers/review.md`

</details>

---

<a id="slide-21"></a>

### 21. 오프라인에서 설계 승인과 검증을 연습합니다

**2일차 3교시**

실습 프로그램은 미리 준비한 Codex 응답을 읽고 임시 폴더에서 실제 테스트를 실행합니다.

#### Windows CMD · 새로 압축을 푼 `day2`

```bat
cd /d C:\DEV\label-lab-v2\day2
set PYTHONUTF8=1

python -B offline.py
```

#### 모의 승인 전 확인

19쪽의 세 사례와 화면에 표시된 입력 및 기대값을 대조합니다.

동의하면 `YES`를 입력합니다. 다른 값을 입력하면 종료됩니다.

`approve` 명령은 복사하지 마세요.

> 실습이 끝나면 임시 폴더가 사라집니다. `day2`의 소스는 처음 상태로 남습니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

모델 응답을 준비된 설계와 코드로 대체하므로 네트워크나 계정이 필요 없습니다. 자동화 조정기 자체는 `python -B -m unittest discover -s automation -v`로 별도 검사할 수 있습니다. 자신이 이미 수정한 사본이라면 ZIP을 새 위치에 풀어 진행합니다.

**참고 자료**  
실습 자료 `day2/offline.py`, `day2/loop.py`, `day2/automation/test_loop.py`

</details>

---

<a id="slide-22"></a>

### 22. 첫 검증은 왜 실패하고 두 번째는 통과했을까요?

**2일차 3교시**

모의 실행에서 같은 테스트 묶음으로 기존 코드와 수정한 코드를 차례로 검사합니다.

#### 검증 0 · 전체 종료 코드 1

**기존 코드에는 `--sort`가 없습니다.**

오류 메시지에 다음 문구가 보입니다.

```text
unrecognized arguments: --sort
```

새 사례를 추가하자 필요한 기능이 빠져 있다는 사실이 드러납니다.

#### 검증 1 · 전체 종료 코드 0

**수정 후 테스트 6개가 통과합니다.**

```text
Ran 6 tests
OK
```

기존 메서드 5개에 새 메서드 1개가 추가됩니다. 구현 시도는 1회입니다.

> **기록지 07**  
> 검증별 종료 코드와 첫 실패 원인을 적으세요. 새 메서드 하나는 몇 가지 입력을 검사할까요?

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

새 메서드가 세 가지 입력을 두 실행 경로에서 검사합니다. 검증 0의 전체 종료 코드 1과 옵션 해석에 실패한 개별 프로그램의 종료 코드 2를 구분합니다. 이미 모든 사례를 만족하는 구현은 조정기가 추가 구현 요청을 생략할 수 있습니다.

**참고 자료**  
실습 자료 `day2/offline.py` 실행 기록, `day2/automation/verify.py`, `day2/loop.py`

</details>

---

<a id="slide-23"></a>

### 23. 선택 실습 · Codex에 정렬 기능을 요청합니다

**2일차 4교시**

`day2` 사본에서 Codex CLI 로그인과 `loop.config.json`의 모델 설정을 먼저 확인합니다.

#### Windows CMD · 로그인과 등록 방법

```bat
where codex
codex.cmd --version
codex.cmd login status

python loop.py submit ^
  "--sort를 줄 때만 오름차순으로 정렬해줘."
```

#### 실습에서 보완할 조건

왼쪽은 짧은 예시입니다. 실습에서는 `README.md`에 있는 `submit` 명령을 한 번만 실행하세요.

Beta ALPHA beta로 기본 순서와 정렬 순서를 모두 확인하도록 요청하고 화면에 나온 요청 ID를 적습니다.

> 요청, 소스, 테스트, 요구사항과 실패 로그가 모델에 전달될 수 있고 계정 사용량이 발생합니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

왼쪽 예시와 실습 명령을 중복 실행하지 마세요. 수업용 전체 명령은 다음과 같습니다.

```bat
python loop.py submit "--sort를 주면 정규화와 중복 제거 후 오름차순으로 정렬해줘. 생략하면 첫 등장 순서를 유지해줘. Beta ALPHA beta로 두 경우를 검증해줘."
```

실행 전에 계정의 모델 사용 가능 여부와 네트워크를 확인합니다. 생성된 코드는 현재 사용자 권한으로 실행되므로 교육용 사본을 사용합니다. 오프라인 참여자는 19쪽 표를 토대로 요구 문장을 씁니다.

**참고 자료**  
실습 자료 `README.md`, `day2/loop.config.json`, `docs/new-request-walkthrough.md`

</details>

---

<a id="slide-24"></a>

### 24. 설계와 검증 사례를 읽고 승인 여부를 결정합니다

**2일차 4교시**

`python loop.py show REQ-002`로 상태를 확인합니다. `REQ-002`는 화면에 나온 요청 ID로 바꾸세요.

#### 승인 대기 · 검토할 사항

**설계 버전과 사례를 읽습니다.**

정렬할 때만 alpha가 먼저 나오나요? 기본값에서는 beta가 먼저 나오나요? 빈 라벨은 한 번 남나요?

제안에서 빠진 조건은 따로 적습니다.

#### 검토 후 · 선택할 명령

**동의하면 `approve`를 실행합니다.**

`show`가 표시한 승인 명령 전체를 64자리 SHA-256까지 복사합니다.

수정이 필요하면 `revise`로 전체 요구를 다시 보내고 새 버전을 검토합니다.

> 승인하면 검증이 시작되고 필요할 때 구현을 요청합니다. `submit`을 반복하면 새 요청이 생깁니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

설계 버전과 확인한 사례를 소리 내어 읽습니다. 승인 명령은 현재 온라인 요청의 `show`에서만 가져옵니다. 오프라인 실습의 임시 명령을 붙여 넣지 않습니다. 승인된 사례는 조정기가 테스트로 만들고, 기존 구현부터 검증합니다. 검증을 통과한 코드와 테스트만 작업 사본에 반영합니다.

**참고 자료**  
`docs/new-request-walkthrough.md` 3~4단계, `loop.py`

</details>

---

<a id="slide-25"></a>

### 25. 중단 사유에 따라 다음 명령이 달라집니다

**2일차 5교시**

먼저 `python loop.py show REQ-002`를 실행해 상태와 최근 기록을 읽습니다.

| 관찰한 상황 | 다음 행동 | 판단 근거 |
| --- | --- | --- |
| 승인 대기 | `show`로 조회 | 최신 설계의 버전과 기대값을 확인합니다. |
| 접속 장애를 해결함 | `resume`으로 재개 | 진행 중인 실행이 끝났는지 먼저 확인합니다. |
| 소스나 설계가 바뀜 | `revise`로 재설계 | 전체 요구사항을 보내고 새로 승인합니다. |
| 같은 실패가 반복됨 | 기록 검토 후 `revise` | 실패 입력을 찾아 요구사항에 추가합니다. |

> **기록지 08**  
> 현재 설정은 구현 요청 최대 8회, 같은 실패 연속 3회, 한 번 실행할 때 최대 1,800초입니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

예시 명령은 `python loop.py resume REQ-002`입니다. 기준을 바꿀 때는 `python loop.py revise REQ-002` 뒤에 따옴표로 감싼 전체 요구를 붙입니다. 두 명령의 목적을 구분합니다. 등록을 반복하지 않고 기존 ID를 사용합니다. 연결 복구와 기준 변경 사례를 하나씩 주고 명령을 고른 이유를 묻습니다.

**참고 자료**  
실습 자료 `day2/loop.config.json`, `loop.py`, `docs/new-request-walkthrough.md` 6단계

</details>

---

<a id="slide-26"></a>

### 26. 완료 기록과 실제 출력을 대조합니다

**2일차 5교시**

온라인 요청이 완료된 사본에서 테스트를 다시 돌리고 두 명령의 첫 줄을 비교합니다.

#### Windows CMD · 온라인 실습 완료 후

```bat
python -B -m unittest discover -s tests -v

python -B normalize_labels.py ^
  Beta ALPHA beta

python -B src/normalize_labels.py ^
  --sort Beta ALPHA beta
```

#### `REQ-002`의 확인 예시

`changes/REQ-002.md`에서 최근 결과를, 같은 이름의 JSON에서 시도 횟수와 실패 로그를 찾습니다.

`tests/test_req_002.py`를 열어 승인한 입력이 들어 있는지 봅니다.

> 기대하는 첫 줄은 기본 실행에서 beta, 정렬 실행에서 alpha입니다. 오프라인은 22쪽의 로그를 사용하세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

실제 ID와 버전에 맞게 파일명을 바꿉니다. 승인 대상 문서는 `docs/design-REQ-002-v1.json`입니다. 기본 5개와 새 메서드 한 개가 있으면 6개를 실행합니다. 결과가 다르면 변경된 소스와 테스트를 확인합니다. 모의 실행은 종료 후 파일이 남지 않으므로 온라인 적용으로 기록하지 않습니다.

**참고 자료**  
`docs/new-request-walkthrough.md` 5단계, 실습 자료 `README.md`

</details>

---

<a id="slide-27"></a>

### 27. 평가 과제 · 빈 라벨을 선택적으로 제외하세요

**2일차 6교시**

`challenge`에는 `--sort`가 구현돼 있습니다. `--drop-blank`를 지정할 때만 빈 라벨을 제외하세요.

#### Windows CMD · 평가용 폴더

```bat
cd /d C:\DEV\label-lab-v2\challenge
set PYTHONUTF8=1

python -B -m unittest discover -s tests -v
```

#### 시작 코드의 실행 결과

```text
Ran 6 tests
FAILED (errors=6)
```

각 경로에서 새 옵션을 쓰는 사례가 세 개씩 있어 총 여섯 번 실패합니다.

`src/normalize_labels.py`를 고칩니다.

> 기본 실행에서는 빈 줄을 한 번 남겨야 합니다. 기존 함수와 테스트의 기대값은 유지하세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

실습 중인 `day2` 폴더를 수정하거나 복사할 필요가 없습니다. 처음에는 인자 분석기가 `--drop-blank`를 알지 못하므로 개별 프로그램의 종료 코드는 2입니다. `tests/test_options.py`의 한 메서드가 다섯 사례를 두 경로로 검사합니다. 하위 테스트의 오류 수를 테스트 메서드 수와 구분하세요.

**참고 자료**  
실습 자료 `challenge/src/normalize_labels.py`, `challenge/tests/test_options.py` 시작 상태

</details>

---

<a id="slide-28"></a>

### 28. 옵션 두 개로 달라지는 출력 네 가지

**2일차 6교시**

처음 네 행의 입력은 `["B", "  ", "A", ""]`입니다. 마지막 행에는 공백 라벨 하나만 넣습니다.

| 명령줄 옵션 | 기대 출력 목록 | 검증할 동작 |
| --- | --- | --- |
| 없음 | `["b", "", "a"]` | 빈 줄을 처음 나온 위치에 남깁니다. |
| `--sort` | `["", "a", "b"]` | 빈 줄이 첫 줄로 이동합니다. |
| `--drop-blank` | `["b", "a"]` | 빈 줄만 빠지고 순서를 유지합니다. |
| `--sort --drop-blank` | `["a", "b"]` | 빈 줄을 뺀 뒤 정렬합니다. |
| `--drop-blank`  (공백만 입력) | `[]` | 출력은 0줄입니다. |

> **기록지 09**  
> 옵션별 출력을 먼저 적으세요. 마지막 행에서 빈 줄이 한 줄 나오면 어느 조건을 확인해야 할까요?

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

아래쪽 두 열을 가리고 각자 기대값부터 쓰게 해도 좋습니다. 마지막 사례에서 빈 문자열을 제거하고 출력할 값이 없을 때 print를 한 번 호출해 버리면 빈 줄이 생깁니다. 공백을 제거한 뒤 빈 값을 걸러야 공백뿐인 입력도 제외됩니다.

**참고 자료**  
실습 자료 `challenge/tests/test_options.py`의 cases, `worksheet.md` 09

</details>

---

<a id="slide-29"></a>

### 29. 빈 줄을 놓치지 않으려면 출력을 어떻게 읽을까요?

**2일차 7교시**

`test_options`는 두 스크립트의 표준 출력을 줄 단위 목록으로 바꿔 기대값과 비교합니다.

#### Python · 하위 테스트에서 실행하는 코드

```python
result = subprocess.run(
  [sys.executable, "-B", script, *args],
  capture_output=True, text=True,
  check=True,
)
actual = result.stdout.splitlines()
self.assertEqual(actual, expected)
```

#### 출력 문자열을 목록으로 바꾼 결과

출력 0줄은 `[]`입니다. 빈 줄 한 개는 `[""]`입니다.

출력 전체에 `strip()`을 먼저 적용하면 맨 앞이나 끝의 빈 줄이 사라집니다.

`check=True`는 비정상 종료를 알립니다.

> 5개 사례를 두 경로에서 각각 실행합니다. 하위 테스트 10개가 한 메서드에 들어 있습니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

슬라이드의 코드는 `challenge` 루트에서 실행하는 경우에 맞게 작업 경로 지정을 생략했습니다. 제공된 파일은 cwd에 프로젝트 루트를 명시합니다. 빈 줄을 찾는 비교문에 도달하기 전에 CalledProcessError가 났다면 지원하지 않는 옵션이 있는지 먼저 확인합니다.

**참고 자료**  
실습 자료 `challenge/tests/test_options.py`, `challenge/extra/test_boundaries.py`

</details>

---

<a id="slide-30"></a>

### 30. 해설 · 정규화가 끝난 뒤 빈 값을 거릅니다

**2일차 7교시**

`main` 함수에서 새 옵션을 등록하고, 정규화한 목록에서 필요한 경우에만 빈 문자열을 제거합니다.

#### Python · 기존 `--sort` 등록 다음부터

```python
parser.add_argument(
  "--drop-blank", action="store_true")
args = parser.parse_args()
labels = normalize_labels(args.labels)
if args.drop_blank:
  labels = [x for x in labels if x != ""]
if args.sort:
  labels.sort()
```

#### 지켜야 할 두 가지

기본 함수는 빈 문자열을 보존합니다. 제외 여부는 `main`에서 결정합니다.

기존 출력 반복문은 그대로 둡니다.

27쪽의 테스트 명령을 다시 실행해 6개가 모두 통과하는지 확인합니다.

> 기본 실행에서 빈 줄이 사라졌다면 필터가 옵션 조건 안에 있는지 확인하세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

먼저 수강생의 코드가 동작하는지 확인한 뒤 해설을 공개합니다. 기존 parse_args부터 정렬까지의 구간을 슬라이드 예시로 바꾸고 `main` 함수 내부 들여쓰기를 맞춥니다. 변수 x는 해설 파일의 label과 같은 역할입니다. `normalize_labels`에 기본 필터를 넣으면 `AC-006`이 깨집니다.

**참고 자료**  
실습 자료 `answers/drop_blank.py`, `challenge/src/normalize_labels.py`

</details>

---

<a id="slide-31"></a>

### 31. 추가 테스트로 확인할 네 가지 경계 사례

**2일차 8교시**

`challenge` 폴더에서 `python -B -m unittest discover -s extra -v`를 실행합니다.

| 검증 범위 | 전달할 인자 목록 | 기대 출력 목록 |
| --- | --- | --- |
| 라벨 없음 | `["--sort", "--drop-blank"]` | `[]` |
| 옵션 모양의 값 | `["--", "--SORT", "--sort"]` | `["--sort"]` |
| 옵션 순서 반전 | `["--drop-blank", "--sort", "B", "", "a", " b "]` | `["a", "b"]` |
| 내부 공백 유지 | `["--drop-blank", "서울  DEV!", "", "서울 dev!"]` | `["서울  dev!", "서울 dev!"]` |

> **기록지 10**  
> 각 행의 결과를 예측하세요. 추가 4개도 두 스크립트에서 모두 통과해야 합니다.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

기본 테스트 6개와 추가 테스트 4개는 서로 다른 명령으로 실행합니다. 단독 `--` 뒤에서는 `--SORT`가 라벨이 되어 소문자로 바뀌고 중복이 제거됩니다. 마지막 행은 안쪽 공백이 두 칸과 한 칸인 라벨을 서로 다르게 취급합니다. 동료에게 추가로 실패할 수 있는 입력 하나를 부탁합니다.

**참고 자료**  
실습 자료 `challenge/extra/test_boundaries.py`, `answers/review.md`

</details>

---

<a id="slide-32"></a>

### 32. 동료에게 첫 실패와 수정 근거를 설명하세요

**2일차 8교시**

항목마다 결과와 근거가 모두 있으면 2점, 하나만 있으면 1점, 확인할 수 없으면 0점입니다.

| 평가 항목 | 동료에게 물어볼 질문 | 확인할 자료 |
| --- | --- | --- |
| 첫 실패 분석 | 첫 번째 차이는 어느 입력에서 생겼나요? | `test_order`의 실패 로그 |
| 기본 동작 보존 | 첫 등장 순서와 빈 줄, 내부 공백을 지켰나요? | `day1`의 구현과 테스트 4개 |
| 정렬 설계 검토 | 항상 정렬하는 구현을 어떻게 찾아냈나요? | 기록지 06의 반례 |
| 두 경로 검증 | 옵션 조합과 경계 사례를 모두 확인했나요? | 기본 6개와 추가 4개 결과 |
| 실행 결과 판단 | 어떤 상황에서 작업을 재개하거나 재설계하나요? | 기록지 07과 08의 판단 근거 |

> **총 10점**  
> `day1`의 구현과 테스트, `challenge`에서 수정한 소스, 동료의 반례를 적은 기록지를 제출하세요.

<details>
<summary>강사용 발표자 노트와 참고 자료</summary>

마지막 발표는 각자 처음 실패한 한 줄과 자신이 근거로 삼은 테스트를 보여 주는 방식으로 진행합니다. 실행하지 않은 온라인 작업은 미확인으로 표시합니다. 모의 실습 내용을 설명하고 올바른 재개 기준을 제시해도 동일하게 평가합니다. 재검토할 사항을 한 가지씩 기록하게 합니다.

**참고 자료**  
실습 자료 `worksheet.md`, `answers/review.md`의 채점 예시

</details>
