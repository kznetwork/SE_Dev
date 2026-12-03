# 2단계 프로젝트 등록·요청 접수 검증

2026-12-03에 라벨 관리 도구를 등록하고 요청 두 건을 순서대로 접수했다. 두 번째 접수가 끝난 뒤 요청마다 새 PowerShell 프로세스에서 조회했다. 두 조회 모두 프로젝트 ID, 작업 경로, 요청 ID, 목적, 제약, 현재 단계, 절차 버전이 기대값과 일치했다. 검증 종료 코드는 0이었다.

| 요청 | 목적 | 제약 | 조회된 단계 |
| --- | --- | --- | --- |
| [REQ-001](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-001.json) | 입력 라벨의 공백과 대소문자를 정규화한다. | 첫 등장 순서를 보존한다. | 접수 |
| [REQ-002](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-002.json) | 라벨별 등장 횟수를 집계한다. | 빈 라벨은 집계에서 제외한다. | 접수 |

두 번째 요청 접수 전후에 첫 번째 요청 파일의 SHA-256이 `D4F27C5F0BD2EF633DD077DE48F4395941E617E96779E410079DAB6E418C03BD`로 일치했다.

## 샘플 조회

PowerShell에서 아래 명령을 실행하면 저장된 요청 본문을 JSON으로 볼 수 있다.

```powershell
$loop = 'C:\DEV\project-loop\scripts\loop.ps1'
$sample = 'C:\DEV\project-loop\samples\stage2'
pwsh -NoProfile -File $loop -Show -ProjectPath $sample -RequestId REQ-001
pwsh -NoProfile -File $loop -Show -ProjectPath $sample -RequestId REQ-002
```

## 다른 프로젝트 등록과 접수

기존 프로젝트 폴더를 지정해 한 번 등록한 뒤 요청마다 목적과 제약을 전달한다. 아래 예시에서 경로와 요청 내용은 대상 프로젝트에 맞게 바꾼다.

```powershell
$loop = 'C:\DEV\project-loop\scripts\loop.ps1'
$project = 'C:\DEV\my-project'
pwsh -NoProfile -File $loop -Register -ProjectPath $project -Name '내 프로젝트'
pwsh -NoProfile -File $loop -Submit -ProjectPath $project -Purpose '월별 집계표 생성' -Constraints '원본 파일 보존'
```

등록 시 프로젝트 폴더의 `loop.config.json`에 프로젝트 ID, 절대 경로, 접수 절차 버전과 초기 단계를 저장한다. 조정기는 이 설정으로 요청별 상태 파일을 `project-loop/runs/<프로젝트 ID>/REQ-번호.json`에 생성한다. 요청 번호는 프로젝트마다 001부터 시작한다. [샘플 프로젝트 설정](../project-loop/samples/stage2/loop.config.json)
