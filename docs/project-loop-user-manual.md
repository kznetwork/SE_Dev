# 프로젝트 루프 사용자 매뉴얼

**사용 판정 · 2026-12-03** — Windows에서 프로젝트 폴더를 한 번 등록하면 작업 규칙, 로컬 스킬, 기본 문서와 작업 디렉터리가 생성된다. 요청을 접수할 때마다 `changes/REQ-번호.md`와 중앙 상태 JSON이 함께 생긴다. 생성된 기본 문서에 제품별 요구사항과 결정 이유를 작성하고, 검증 명령이 담긴 설계 JSON을 제출한다.

점검 환경은 PowerShell 7.6.9다. 두 인수 프로젝트에 `-Show -WithHistory`를 실행해 각각 완료된 `REQ-001`과 후속 `REQ-002`를 확인했다. 라벨의 `Order` 검사는 `[beta,alpha]`, 파일 집계의 `Direct` 검사는 파일 2개·8바이트를 출력했고 둘 다 종료 코드 0이었다. [라벨 인수 결과](project-loop-stage6-labels-acceptance.md) · [파일 집계 인수 결과](project-loop-stage6-files-acceptance.md)

## 1. 무엇이 준비되어 있는가

| 제안한 위치 | 현재 동작과 준비할 일 |
| --- | --- |
| `C:\DEV\project-loop\scripts\loop.ps1` | 실제 명령 진입점이다. 같은 폴더의 설계·검증·재개·유지보수 스크립트를 함께 사용한다. |
| `project-loop\templates\` | `intake-v1.json`과 `execution.json`은 절차와 실행 설정의 기본값이다. `project/`에는 작업 규칙·기본 문서가 있으며 `change.md`는 요청별 문서 양식이다. |
| `project-loop\skills\project-loop\SKILL.md` | 공통 절차의 원본이다. 등록 시 [공통 스킬](../project-loop/skills/project-loop/SKILL.md)을 프로젝트의 `.agents/skills/project-loop/SKILL.md`에 복사한다. 이미 배포한 사본은 해당 프로젝트에서 관리한다. |
| `project-loop\runs\` | 실제 기본 단위는 **프로젝트 GUID 폴더 아래의 요청 JSON 파일**이다. 예를 들어 `runs\<GUID>\REQ-001.json`에 상태·설계·승인·검증 결과가 들어간다. 같은 폴더에 잠금 파일과 Codex 수정 응답이 생길 수 있다. 조회에는 `-Show`를 쓴다. |
| `<프로젝트>\loop.config.json` | ID·이름·절대 경로·절차 버전과 실행 한도를 생성한다. 자동 수정을 사용할 경우 `execution.targetFile`과 `execution.model`을 채운다. **검증 명령은 설계 JSON의 각 작업에** 넣는다. |
| `AGENTS.md`, `.agents\skills\project-loop\SKILL.md` | 등록할 때 생성한다. 팀에서 이미 작성한 같은 경로의 파일은 기존 내용을 유지한다. |
| `docs\requirements.md`, `docs\design.md` | 등록 시 누락된 문서를 생성한다. 사람이 관리하는 요구사항·설계 문서이며, 실행에 사용할 승인 입력은 별도의 설계 JSON이다. |
| `changes\REQ-001.md` | 접수 시 작업 메모를 생성한다. 조정기는 단계가 바뀔 때 **최신 실행 상태** 영역에 설계 버전·승인 여부, 최근 검증 결과·종료 코드, 마지막 전환 시각을 반영한다. 전체 이력은 `-Show`로 조회한다. |
| `src\`, `tests\` | 등록 시 디렉터리를 준비한다. 제품 담당자가 소스와 검사를 채운다. 자동 수정은 지정된 `src/` 아래의 기존 파일 한 개에 적용된다. 각 검사는 제품 폴더에서 실행되어 종료 코드로 결과를 전달한다. |

기존 소스가 있는 **미등록 폴더**에도 같은 등록 명령을 쓸 수 있다. 이미 등록된 폴더는 재등록 시 기존 설정을 보호하기 위해 오류를 반환한다. 이전 버전에서 등록한 프로젝트도 다음 접수부터 변경 문서를 받는다. 기존 요청의 문서가 필요하면 해당 요청의 `-Show` 결과로 보완한다.

초기화 동작은 [등록·접수 검증 스크립트](../project-loop/samples/scaffold/verify.ps1)로 재현할 수 있다. 이 검사는 새 임시 경로에 조정기와 템플릿을 복사해 새 프로젝트 생성, 두 요청 문서와 상태 JSON의 일치, 중간 실패 후 복구, 기존 파일 보존을 확인한다.

```powershell
$testPath = Join-Path ([IO.Path]::GetTempPath()) ('loop-scaffold-' + [guid]::NewGuid().ToString('N'))
pwsh -NoProfile -File 'C:\DEV\project-loop\samples\scaffold\verify.ps1' -TestDirectory $testPath
```

## 2. 먼저 기존 샘플로 확인하기

**PowerShell 7.5 이상**에서 실행한다. 다음 명령은 저장된 요청을 조회하고 샘플 검사를 한 번 실행한다.

```powershell
$loop = 'C:\DEV\project-loop\scripts\loop.ps1'
$sample = 'C:\DEV\project-loop\samples\stage6\labels'
$view = pwsh -NoProfile -File $loop -Show -WithHistory -ProjectPath $sample -RequestId REQ-001 | ConvertFrom-Json
$view.request | Select-Object projectName, requestId, stage
$view.followups | Select-Object requestId, purpose, stage
pwsh -NoProfile -File "$sample\tests\verify-labels.ps1" -Case Order
```

기대 결과는 원본 단계 `완료`, 후속 요청 `REQ-002`, 검사 출력 `PASS Order [beta,alpha]`다. 여기까지는 모델 호출이 필요하지 않다. 실패한 소스를 자동 수정할 때는 Codex CLI, 로그인된 계정, 해당 계정에서 사용 가능한 모델이 필요하다.

## 3. 새 프로젝트 한 건을 직접 운영하기

아래 블록은 **같은 PowerShell 세션에서 위에서 아래로** 실행하는 연습이다. `C:\DEV\label-practice`를 새 폴더로 만들고 인수 샘플의 설계·제품·검사를 재사용한다. 기존 프로젝트에 적용할 때는 이미 있는 제품 폴더를 지정하고 자체 소스와 검사를 사용한다. 등록된 폴더는 기존 설정의 프로젝트 ID와 경로를 유지한다.

### 등록과 실행 설정

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$loop = 'C:\DEV\project-loop\scripts\loop.ps1'
$sample = 'C:\DEV\project-loop\samples\stage6\labels'
$p = 'C:\DEV\label-practice'
if (Test-Path -LiteralPath $p) { throw '연습용으로 아직 존재하지 않는 경로를 선택하세요.' }
New-Item -ItemType Directory -Path $p | Out-Null
pwsh -NoProfile -File $loop -Register -ProjectPath $p -Name '라벨 연습'

$configPath = Join-Path $p 'loop.config.json'
$config = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json -AsHashtable
$config.execution.targetFile = 'src/normalize-labels.ps1'
$config.execution.model = 'gpt-6.1-sol'
$config | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $configPath -Encoding utf8
```

등록 후 `AGENTS.md`, `.agents/skills/project-loop/SKILL.md`, `docs/requirements.md`, `docs/design.md`를 열어 팀 규칙과 작업 내용을 확인한다. 기본 한도는 검증·수정 합계 8회(`maxAttempts`), 같은 검증 실패 3회(`maxIdenticalFailures`), 경과 시간 1,800초(`maxSeconds`)다. 조정기는 첫 검증에서 실행 설정을 요청 기록에 저장한다. 모델 이름은 해당 계정의 지원 모델로 선택한다.

### 요청 접수와 설계 확인

```powershell
$request = pwsh -NoProfile -File $loop -Submit -ProjectPath $p -Purpose '라벨의 공백과 대소문자 정규화' -Constraints '첫 등장 순서 보존' | ConvertFrom-Json
$id = $request.requestId
Get-Content -LiteralPath (Join-Path $p $request.changeFile) -Raw
$designFile = Join-Path $p 'docs\design-v1.json'
Copy-Item -LiteralPath 'C:\DEV\project-loop\samples\stage3\design-v1.json' -Destination $designFile
$design = pwsh -NoProfile -File $loop -Design -ProjectPath $p -RequestId $id -DesignFile $designFile | ConvertFrom-Json
Get-Content -LiteralPath $designFile -Raw
$design | Select-Object version, sha256, stage
```

사용자가 각 작업의 `task`(할 일), `acceptance`(기대 결과), `verify`(실행할 명령)를 읽고 승인 범위를 결정한다. 연습 설계에는 입력 세 개를 `beta, alpha` 순서로 정규화하는 기준과 `pwsh -NoProfile -File tests/verify-labels.ps1 -Case Order`가 들어 있다. **이 버전의 본문과 실행할 명령을 확인하고 승인할 때만** 다음 블록을 실행한다.

```powershell
pwsh -NoProfile -File $loop -Approve -ProjectPath $p -RequestId $id -Version $design.version -Sha256 $design.sha256
pwsh -NoProfile -File $loop -StartImplementation -ProjectPath $p -RequestId $id
```

승인은 요청·버전·본문 해시에 연결된다. 요구나 검사 명령을 바꾸면 수정된 JSON을 `-Design`으로 다시 등록하고 새 버전을 확인한다.

### 구현, 검증, 완료

```powershell
Copy-Item -LiteralPath "$sample\src\normalize-labels.ps1" -Destination "$p\src\normalize-labels.ps1"
Copy-Item -LiteralPath "$sample\tests\verify-labels.ps1" -Destination "$p\tests\verify-labels.ps1"
pwsh -NoProfile -File $loop -Run -ProjectPath $p -RequestId $id
```

`-StartImplementation`은 구현 단계로 진입한다. 이 예제는 바로 앞에서 복사한 소스를 검증한다. 실제 프로젝트에서는 해당 단계에서 승인된 초기 구현과 테스트를 준비한다. `-Run`은 검증에 실패하면 실패 출력과 지정 소스를 Codex에 전달해 수정·재검증한다. 샘플의 기대 단계는 `검증 통과`다. 통과를 확인한 후 완료 처리한다.

```powershell
pwsh -NoProfile -File $loop -Complete -ProjectPath $p -RequestId $id
$state = pwsh -NoProfile -File $loop -Show -ProjectPath $p -RequestId $id | ConvertFrom-Json
$state.stage
$state.execution.checks[-1].tasks | Select-Object command, exitCode, stdout
```

성공 결과는 `완료`와 검사 종료 코드 `0`이다. 요청 문서의 자동 상태 영역만 제품 스냅샷에서 제외된다. 사용자가 검증 후 메모나 소스를 수정하면 완료가 보류되므로 `-Run`으로 다시 검증하고 `-Complete`를 실행한다.

### 요청 문서에 메모 쓰기

`## 계획과 결과` 아래에 작업 계획과 판단 근거를 기록한다. 조정기는 UTF-8 문서에서 `<!-- project-loop:status -->`와 `<!-- /project-loop:status -->` 사이를 관리한다. 두 경계 바깥의 메모와 이관 시점 기록은 유지된다. 검증 명령별 출력은 1,500자까지 표시하며 전체 출력은 중앙 JSON에 있다.

기존 문서는 첫 상태 전환에서 자동 영역을 받는다. 이미 완료된 요청에 바로 반영하거나 저장 오류 후 중앙 기록으로 다시 동기화할 때는 아래 명령을 쓴다. 이 명령은 요청 단계와 승인·검증 이력을 유지한다.

```powershell
pwsh -NoProfile -File $loop -SyncNote -ProjectPath $p -RequestId $id
```

### 후속 요청 연결

```powershell
$child = pwsh -NoProfile -File $loop -Submit -ProjectPath $p -ParentRequestId $id -Purpose '세 번 연속 등장하는 라벨의 회귀 검사 보강' | ConvertFrom-Json
$linked = pwsh -NoProfile -File $loop -Show -WithHistory -ProjectPath $p -RequestId $child.requestId | ConvertFrom-Json
$linked.previous | Select-Object requestId, purpose, completed
```

부모는 같은 프로젝트에서 검증을 마친 요청이어야 한다. 부모에서 `-Show -WithHistory`를 실행하면 `followups`, 자식에서 실행하면 `previous`에 연결된 설계와 실행 이력이 나온다.

## 4. 멈추거나 실패했을 때

| 상태 또는 증상 | 사용자가 확인할 내용과 다음 명령 |
| --- | --- |
| `승인 대기` | `-Show`로 현재 설계 버전·해시를 조회하고 사용자가 본문을 확인한 뒤 `-Approve`한다. |
| `일시 중단`, 프로세스 강제 종료 | 정상 실행의 명령 사이에는 `-Pause`로 저장한다. 이어갈 때는 `-Resume -ProjectPath $p -RequestId $id`를 사용한다. 미확정 작업이 있으면 이전 프로세스 종료와 실제 파일 상태를 확인한 뒤 `-ConfirmVerificationRetry`를 함께 지정한다. 재개는 현재 증거를 대조하며 완료 단계까지 진행할 수 있다. |
| `작업 실행 오류` | `-Show`에서 최근 수정 시도의 오류를 읽는다. 기존 시험에서는 기본 샌드박스의 Windows 액세스 거부 오류 5와 계정에서 지원하지 않는 모델이 관찰됐다. 실행 권한·로그인·모델을 확인한 뒤 허용된 환경에서 수정 및 재검증한다. [실제 복구 사례](project-loop-stage4-result.md) |
| 한도 도달로 `중단` | 요청 기록의 `execution.stop`에서 `reasonCode`, `elapsedSeconds`, `totalAttempts`, `lastError`, `nextAction`을 확인한다. 원인과 범위를 검토한 뒤 다음 작업을 결정한다. `-Resume`은 한도 중단을 자동 해제하지 않는다. |
| `REQUEST_LOCK_UNAVAILABLE` | 같은 요청을 처리 중인 명령이 끝난 뒤 `-Show`로 현재 단계를 확인한다. |
| `PROJECT_BUSY` | 다른 명령이 같은 프로젝트의 파일을 사용 중이다. 조정기는 종료 코드 1로 반환한다. 실행 중인 명령이 끝난 뒤 차단된 명령을 다시 실행한다. `-Show`로 조회할 수 있다. |

재현 가능한 사용 범위와 남은 운영 검증은 프로젝트의 [최종 결과 보고서](project-loop-final-report.md)에서 확인할 수 있다.
