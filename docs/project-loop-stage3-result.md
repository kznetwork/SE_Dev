# 3단계 설계 승인 검증 결과

2026-12-03에 REQ-001의 설계 v1을 등록했다. 원본 요청에서 승인 없이 구현 진입을 시도한 결과 종료 코드 1과 함께 차단됐다. 원본의 현재 단계는 **승인 대기**이며 승인 기록은 0건이다. [원본 요청 상태](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-001.json)

## 승인 및 재승인 시험

별도로 등록한 검증용 프로젝트의 REQ-001에 원본과 같은 목적·제약·v1 설계를 적용했다. v2에서는 공백 제거 후 빈 라벨을 제외하는 작업과 완료 기준 및 검증 명령을 추가했다. 설계 등록, 승인, 구현 시작, 상태 조회는 각각 별도 PowerShell 프로세스에서 실행했다.

| 시도 | 결과 | 검증용 제품 폴더의 표식 |
| --- | --- | --- |
| v1 승인 전 구현 시작 | 차단, 종료 코드 1 | 파일 없음 |
| v1 승인 후 구현 시작 | 구현 단계 진입, 종료 코드 0 | v1 기록 |
| v2 등록 후 구현 시작 | 승인 대기로 복귀, 시작 차단, 종료 코드 1 | v1 파일 해시 유지 |
| v1 버전과 해시로 다시 승인 시도 | 오래된 승인 대상 거부, 종료 코드 1 | v1 유지 |
| v2 승인 후 구현 시작 | 구현 단계 진입, 종료 코드 0 | v2 추가 |

시험 전체의 종료 코드는 0이다. 승인 2건이 각각 프로젝트 ID·요청 ID·버전·설계 본문의 SHA-256에 연결됐고 상태 전환 이력은 6건이었다. 검증 스크립트는 구현 진입 성공 시 표식을 남긴다. 제품 기능 구현과 설계에 적힌 제품 검증 명령의 실행은 4단계 범위다. [검증 로그](../project-loop/samples/stage3/verify.log) · [시험 승인 및 전환 기록](../project-loop/runs/55f85388-323c-4be3-95e1-e5009fbad6f0/REQ-001.json)

## 조정기 사용법

PowerShell 7.5 이상에서 실행한다. 설계 입력 JSON의 각 작업에는 작업 내용(`task`), 완료 기준(`acceptance`), 검증 명령(`verify`)을 적는다. `-Design`은 입력 본문을 버전별로 복사해 보관한다. 파일을 편집한 뒤 같은 명령으로 새 버전을 등록하면 기존 승인은 이력에 남고 현재 요청은 승인 대기로 돌아간다. [v1 설계](../project-loop/samples/stage3/design-v1.json) · [v2 변경 예시](../project-loop/samples/stage3/design-v2.json)

```powershell
$loop = 'C:\DEV\project-loop\scripts\loop.ps1'
$project = 'C:\DEV\project-loop\samples\stage2'
pwsh -NoProfile -File $loop -Show -ProjectPath $project -RequestId REQ-001
```

사용자가 원본 v1 본문과 완료 기준을 확인한 뒤 실행할 승인 명령은 아래와 같다.

```powershell
pwsh -NoProfile -File $loop -Approve -ProjectPath $project -RequestId REQ-001 -Version 1 -Sha256 57E832DA8A833D88FEADABF63D4C78D74E7FD1816166F24420FEA58FB2302C56
```

구현 진입 명령은 `-StartImplementation`이다. 조정기가 현재 본문 해시와 승인 기록을 다시 대조하고 상태를 저장한다. 승인 기록은 제품 폴더 밖의 조정기 실행 기록에 보관한다. 4단계에서 작업 실행기를 연결할 때 쓰기 범위는 제품 폴더로 제한해야 한다.
