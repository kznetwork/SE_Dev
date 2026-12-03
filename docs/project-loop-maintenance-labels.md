# 라벨 관리 도구 유지보수 결과

**인수용 REQ-002 완료.** 부모 REQ-001의 기준인 공백 제거, 소문자 변환, 첫 등장 순서 보존, 중복 제거를 유지했다. 기존 인수본은 이미 수정된 상태였으므로 4단계 실패 기록과 SHA-256이 같은 결함본을 인수용 제품에 일시 적용해 장애를 재현했다. [결함본](../project-loop/samples/maintenance/labels-before.ps1) · [당시 실패 기록](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-001.json)

| 확인 | 결과 |
| --- | --- |
| 결함 재현 | `[' Beta ', 'BETA', 'beta', 'alpha']`에서 중복 제거가 누락돼 `[beta,beta,beta,alpha]`가 출력됐다. 새 회귀 검사의 종료 코드는 1이었다. |
| 수정본 복구 | 정규화한 라벨이 집합에 처음 추가될 때만 출력하는 기존 인수본을 복원했다. 같은 입력의 결과는 `[beta,alpha]`, 종료 코드는 0이었다. |
| 기존 기능 회귀 | 기존 v1의 비연속 중복·순서 보존 검사도 종료 코드 0으로 통과했다. 해당 파일 상태에서 조정기가 요청을 완료 처리했다. |

전달물은 [수정본](../project-loop/samples/stage6/labels/src/normalize-labels.ps1), [추가된 회귀 검사](../project-loop/samples/stage6/labels/tests/verify-repeat.ps1), [실패·재검증·완료 기록](../project-loop/runs/4f66ea0b-03c5-4da4-91e9-d4e12f8e0810/REQ-002.json)이다.

작업공간 루트에서 원본 요청의 후속 목록과 유지보수 요청의 상세 증거를 조회한다.

```powershell
$p = 'project-loop/samples/stage6/labels'
$loop = 'project-loop/scripts/loop.ps1'
$parent = pwsh -NoProfile -File $loop -Show -WithHistory -ProjectPath $p -RequestId REQ-001 | ConvertFrom-Json
$child = $parent.followups | Where-Object requestId -eq 'REQ-002'
pwsh -NoProfile -File $loop -Show -WithHistory -ProjectPath $p -RequestId $child.requestId
```
