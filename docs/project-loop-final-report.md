# 프로젝트 루프 처리 환경 최종 결과 보고서

**2026-12-03 종합 판정 — 계획서의 첫 버전 완료 기준을 모두 충족했다.** 두 프로젝트의 인수, 반복 한도 중단, 운영 계정의 단일 호출 자동 수정·재검증, 프로젝트 단위 직렬 실행을 확인했다. 마지막 유지보수 기준도 라벨 결함 복구와 파일 집계 변경 설계 승인·구현·검증·결과 전달을 마치고 양쪽 부모 요청에서 완료 이력을 조회해 충족했다. [계획서](project-loop-implementation-plan.md)

## 1. 단계별 완료 기준 대조

| 단계 | 판정 | 확인한 결과와 근거 |
| --- | --- | --- |
| 1. 실행 환경 | 조건부 충족 | 실제 모델 응답, JSONL 완료 이벤트, 독립 검사 종료 코드 0을 확보했다. 기본 샌드박스에서는 Windows 오류 5, 기본 모델에서는 HTTP 400이 발생했다. 성공 조건은 승인된 사용자 계정과 지원 모델 `gpt-6.1-sol`이었다. [1단계 결과](project-loop-stage1-result.md) |
| 2. 프로젝트 등록·접수 | 충족 | 같은 프로젝트에서 요청 두 건의 목적·경로·제약·단계를 별도로 조회했다. 두 번째 접수 전후에 첫 요청 파일의 해시가 일치했다. 당시 두 건 모두 접수였으며 원본 REQ-001은 이후 4단계에서 완료됐다. [2단계 결과](project-loop-stage2-result.md) |
| 3. 설계 승인 | 충족 | v1 승인 전과 v2 설계 등록 직후에 구현 진입이 차단됐고 제품 표식이 보존됐다. 이전 v1 승인은 거부됐으며, 현재 버전·본문 해시에 맞는 승인 후에만 진입했다. v2 재승인은 시험 프로젝트에서 검증했고 원본은 사용자가 승인한 v1으로 진행했다. [3단계 결과](project-loop-stage3-result.md) · [승인 시험 로그](../project-loop/samples/stage3/verify.log) |
| 4. 구현·검증 반복 | 수정·재검증 및 세 한도 중단 충족 | 원본 REQ-001에서 중복 라벨로 검사 실패 → Codex 수정 → 같은 검사 성공이 기록됐다. 이후 소스를 바꾸자 완료가 보류됐고 재검증 후 완료됐다. 제품 검사 종료 코드는 `1 → 0 → 0`이다. 당시 모델 호출에는 권한 재시도가 필요했다. 후속 시험에서는 운영 권한을 처음부터 고정해 단일 `-Run`으로 이 경로를 통과했다. [4단계 결과](project-loop-stage4-result.md) · [원본 실행 이력](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-001.json) |
| 5. 중단·재개와 이력 | 재개·연결 기준 충족 | 파일 변경을 감지해 다시 검증했고, B 실행 도중 강제 종료 후 미확정 작업은 보류했다. 종료 확인 후 동시 재개 두 건 중 하나만 B를 재시도했다. 실제 호출은 `A,B / A,B(중단) / B`, 동시 실행 종료 코드는 `0/1`이었다. 유지보수 요청에서 이전 설계·검증 조회도 성공했다. [5단계 결과](project-loop-stage5-result.md) · [동시 실행 출력](../project-loop/samples/stage5/verified/race.json) |
| 6. 두 프로젝트 인수·전달 | 충족 | 각 인수 프로젝트의 REQ-001이 설계 v1 시험 승인, 검증 통과, 완료까지 진행됐다. 라벨은 입력 3개에서 `beta, alpha`를 순서대로 출력했다. 파일 집계는 예제에서 2개·8바이트, 빈 폴더에서 0개·0바이트였다. 두 보고서에 실행법, 검증 증거, 제한, 후속 요청이 있다. [라벨 인수 보고서](project-loop-stage6-labels-acceptance.md) · [파일 집계 인수 보고서](project-loop-stage6-files-acceptance.md) |

**최종 점검에서 직접 재확인한 범위.** 1단계의 저장된 모델 응답·이벤트를 검사하고, 6단계의 제품 검사 세 건을 다시 실행했다. 네 검사 모두 종료 코드 0이었다. 원본 라벨 프로젝트의 파일 3개, 인수 라벨의 3개, 인수 파일 집계의 6개가 각각 최신 통과 기록의 파일 목록 및 SHA-256과 일치했다. 두 인수 프로젝트에서 완료 요청과 후속 요청의 양방향 연결도 다시 조회했다. 모델 호출·강제 종료·경합에 대한 판정은 해당 단계의 실행 기록을 근거로 했다. [모델 이벤트](../project-loop/samples/stage1/model.events.jsonl) · [라벨 실행 기록](../project-loop/runs/4f66ea0b-03c5-4da4-91e9-d4e12f8e0810/REQ-001.json) · [파일 집계 실행 기록](../project-loop/runs/20577584-5f8a-4d6c-97c1-0c6f84605ce9/REQ-001.json)

### 반복 한도 인수 결과 — 세 항목 모두 통과

동일 설계 버전의 실행에서 `maxAttempts`는 **검증 시도 수와 수정 시도 수의 합**이다. 한 검증 시도에 속한 여러 검증 명령은 한 번으로 집계한다. 동일 실패는 검증 명령·종료 코드·표준 출력·표준 오류가 같은 실패의 누적 횟수로 센다. 경과 시간은 해당 설계의 실행 시작부터 중단 판정까지의 시간이다. [한도 판정 코드](../project-loop/scripts/verification.ps1)

| 도달한 한도 | 실제 호출과 중단 사유 | 경과 시간 | 검증 / 수정 / 합계 | 동일 실패 | 기록된 다음 조치 |
| --- | --- | ---: | ---: | ---: | --- |
| 시간 8초 | 45초 대기하는 검사 도중 프로세스 종료. `time_limit` | 8.096초 | 1 / 0 / 1 | 0회 | 장시간 명령과 작업량을 확인하고 작업 분할 또는 시간 예산 조정을 결정한다. [요청 기록](../project-loop/runs/9aa96091-59d7-4041-9407-9d19e1d7f556/REQ-001.json) |
| 총 시도 2회 | 검사 실패 후 수정 1회로 예산 소진. 추가 검사 시작 전 `total_attempt_limit` | 5.703초 | 1 / 1 / 2 | 1회 | 수정 결과와 현재 파일을 대조하고 추가 검증 또는 설계 변경 예산을 결정한다. [요청 기록](../project-loop/runs/121e0d28-a48b-47ba-b7a5-809d163edb50/REQ-001.json) |
| 동일 실패 2회 | 수정 후 같은 명령이 같은 오류로 다시 실패. `identical_failure_limit` | 9.513초 | 2 / 1 / 3 | 2회 | 반복된 출력과 명령을 비교하고 원인 수정 또는 설계 변경을 검토한다. [요청 기록](../project-loop/runs/1aceaccf-d93b-42de-aab5-81f40a20dc4c/REQ-001.json) |

세 요청 모두 실제 `-Run`이 종료 코드 1로 끝났다. 새 프로세스의 `-Show`로 **중단** 상태와 `execution.stop`의 사유, 적용 한도, 중단 시각, 누적 시간·횟수, 마지막 오류, 다음 조치를 확인했다. 각 요청의 호출 횟수는 검증·수정 프로세스가 따로 쓴 로그와 일치했다. 중단 후 `-Complete`와 `-Resume`도 종료 코드 1을 반환했고 추가 호출은 0회였다. 별도 경계 시험에서는 마지막 허용 검증(총 한도 1회)이 통과하면 수정 0회로 완료할 수 있었다.

두 횟수 시험은 외부 모델 응답의 변동을 없애기 위해 동일 소스를 돌려주는 로컬 수정 실행기를 사용했다. 실제 Codex 호출 결과는 아래 운영 권한 시험에 기록했다. 재현하려면 PowerShell 7.5 이상에서 새 시험 경로를 지정한다. [인수 시험 스크립트](../project-loop/samples/limits/verify.ps1) · [실행 로그](../project-loop/samples/limits/verify.log)

```powershell
pwsh -NoProfile -File project-loop/samples/limits/verify.ps1 -TestDirectory project-loop/samples/limits/recheck
```

### 운영 권한에서의 자동 반복 — 통과

2026-12-03 15:11 KST에 운영용 Windows 계정에서 인수 요청 REQ-001의 `-Run`을 **한 번** 호출했다. 검증기가 결함을 발견하고, 조정기가 그 실패 증거를 실제 Codex에 전달해 소스를 수정한 뒤 같은 검증기를 다시 실행했다. 약 18.5초 후 `-Run`이 종료 코드 0을 반환했고, 같은 실행 스크립트가 즉시 `-Complete`를 호출해 완료했다. 두 호출 사이에 파일 편집이나 별도 수정·재개 명령은 없었다. [단일 호출 스크립트](../project-loop/samples/operating/accept.ps1) · [실행 시각과 종료 코드](../project-loop/samples/operating/result.json)

| 확인 항목 | 관찰한 증거 |
| --- | --- |
| 고정한 실행 조건 | 시작 전 Windows 계정 SID의 해시와 설치된 CLI의 절대 경로·SHA-256을 대조했다. 실행 계정은 일반 사용자 토큰, 인증 방식은 기존 ChatGPT 로그인, CLI는 `0.160.1`, 지정 모델은 `gpt-6.1-sol`, 모델 셸은 `read-only`였다. 운영 계정 사용 승인은 시험 시작 전에 받았다. [고정 프로필](../project-loop/samples/operating/profile.json) |
| 첫 검사 실패 | 분을 초로 바꾸는 샘플에서 1분의 기대값은 60, 실제값은 6이었다. 검증 종료 코드 1과 실패 출력이 첫 시도에 남았다. [요청·검증 기록](../project-loop/runs/85656eff-11b2-4e99-8303-d9e76dbab3f5/REQ-001.json) |
| 실제 수정 1회 | 실패한 시도 1을 참조해 `codex exec`가 곱셈 계수를 6에서 60으로 수정했다. CLI 종료 코드는 0이고 JSONL에 최종 모델 응답과 `turn.completed`가 남았다. 응답 본문이 적용된 소스와 일치했다. [모델 응답](../project-loop/runs/85656eff-11b2-4e99-8303-d9e76dbab3f5/REQ-001-worker-82343cea-88bb-466c-a9e5-d607eb7fa346.txt) · [최종 소스](../project-loop/samples/operating/product/src/convert-minutes.ps1) |
| 재검증과 완료 | 같은 검증기에서 0·1·15·60분이 각각 0·60·900·3,600초로 통과했다. 검사 종료 코드는 0이다. 최종 검사 전후 스냅샷과 완료 후 디스크에서 다시 계산한 세 파일의 스냅샷은 모두 `08505979D0832A56DEED63F941975D99C86193F023AE07956BEE4586C18D2AFD`였다. [검증기](../project-loop/samples/operating/product/tests/verify-seconds.ps1) · [완료 기록](../project-loop/samples/operating/result.json) |

무개입 판정은 위 조건에서 실행한 산술식 샘플 한 건에 적용된다. 모델이 반환한 소스는 조정기가 지정 파일에 기록했고, 검증기는 허용된 산술식 문법을 확인한 뒤 실행했다. CLI 초기화 때 조직 정책에 따라 승인 정책이 `OnRequest`로 적용됐으며, 이번 모델 호출 중 추가 승인은 발생하지 않았다.

### 프로젝트 단위 직렬 실행 — 통과

같은 프로젝트의 REQ-001과 REQ-002를 각각 승인해 준비한 뒤, 두 PowerShell 프로세스에 같은 시작 신호를 주어 `-Run`을 호출했다. 먼저 잠금을 얻은 REQ-002의 검증을 실행 중에 붙잡아 둔 상태에서 REQ-001이 어떻게 종료되는지 확인했다. [인수 시험 스크립트](../project-loop/samples/serial/verify.ps1) · [두 프로세스의 출력과 종료 코드](../project-loop/samples/serial/verified/race.json)

| 확인 항목 | 실제 결과 |
| --- | --- |
| 한 요청만 실행 | REQ-002만 제품 검사에 진입했다. REQ-001은 `PROJECT_BUSY`, 종료 코드 1로 즉시 차단됐고 제품 검사 호출은 0회였다. 차단 전후 REQ-001 상태 파일의 SHA-256이 `75687CCF0663…`로 일치했다. [시험 결과](../project-loop/samples/serial/verified/result.json) |
| 첫 요청 종료 후 두 번째 실행 | REQ-002 검증 종료 코드 0과 완료 처리를 확인한 뒤 REQ-001을 다시 실행했다. 제품의 호출 기록은 **002 진입 → 002 종료 → 001 진입 → 001 종료**였다. 두 요청 모두 검증 1회, 검사 종료 코드 0, 최종 상태 `완료`였다. [실제 호출 순서](../project-loop/samples/serial/verified/calls.txt) · [REQ-002](../project-loop/runs/deadac8e-006e-4024-992c-cbfab02993fa/REQ-002.json) · [REQ-001](../project-loop/runs/deadac8e-006e-4024-992c-cbfab02993fa/REQ-001.json) |

**운영 방식은 즉시 차단 후 재시도다.** 제품 파일을 사용하는 명령은 프로젝트별 `runs/<프로젝트 ID>/.project.lock`을 배타적으로 연다. `-Run`과 `-Resume`은 검증·수정 반복과 마지막 상태 저장까지 잠금을 보유한다. 요청 문서를 제품 폴더에 쓰는 `-Submit`에도 같은 잠금을 적용한다. `-Show`로는 실행 중에도 상태를 조회할 수 있다. 명령이 끝나면 잠금이 풀리므로 별도 호출인 `-Complete`는 잠금을 다시 얻고 현재 스냅샷을 검증한다. [잠금 구현](../project-loop/scripts/loop.ps1) · [실행 구간](../project-loop/scripts/design.ps1) · [운영 안내](project-loop-user-manual.md)

변경된 조정기의 격리 사본으로 기존 5단계 회귀 시험도 통과했다. 같은 요청의 동시 재개는 종료 코드 0과 1로 나뉘었고, 검증 명령 호출 순서는 `A,B,A,B,B`였다. [재개 회귀 시험](../project-loop/samples/stage5/verify.ps1)

### 유지보수 인수 결과

| 프로젝트 | 요청 처리 및 부모 이력 조회 |
| --- | --- |
| 라벨 관리 도구 | 기존에 수정된 인수본에서 4단계와 해시가 같은 과거 결함을 재현했다. 연속 중복 검사는 종료 코드 1로 실패했고, 중복 제거 수정본 복원 후 새 검사와 기존 순서 검사가 모두 0으로 통과했다. 부모 REQ-001의 후속 목록에서 완료된 REQ-002를 찾아 상세 이력 `1 → 0, 0`과 부모 v1 설계·완료 시각을 대조했다. [결과 전달서](project-loop-maintenance-labels.md) |
| 파일 집계 도구 | 사용자 승인 해시 `76D39FE1…B12D52`에 연결된 설계 v1을 구현했다. 기존 합계·빈 폴더·확장자별 합계 검사가 모두 종료 코드 0이었다. 전달 후 부모 REQ-001의 후속 목록에서 완료된 REQ-002를 찾아 승인 해시, 세 검사 결과, 부모 완료 시각을 대조했다. [결과 전달서](project-loop-maintenance-files.md) · [완료 기록](../project-loop/runs/20577584-5f8a-4d6c-97c1-0c6f84605ce9/REQ-002.json) |

## 2. 최종 인수 판정

공통 환경의 필수 후속 작업은 모두 완료됐다. 아래 항목은 시험한 환경과 범위의 경계를 기록한다.

### Git 프로젝트의 변경 감지 — 세 경우 모두 통과

2026-12-03에 Git 2.53.0.windows.3으로 독립 저장소 세 개를 생성했다. 각각 깨끗한 작업 트리에서 첫 검증을 통과시킨 뒤 한 가지 조건만 바꿨다. 세 경우 모두 이전 통과 증거로 실행한 `-Complete`는 종료 코드 1과 `재검증 필요`를 반환했다. 같은 검사를 다시 실행해 종료 코드 0을 얻은 후 `-Complete`가 종료 코드 0으로 완료됐다. [재현 스크립트](../project-loop/samples/git-detection/verify.ps1)

| 시험 | Git 상태와 검증 스냅샷에서 확인한 차이 | 실행 증거 |
| --- | --- | --- |
| 커밋 변경 | 빈 커밋으로 HEAD만 변경했다. 작업 트리는 깨끗했고 검증 대상 파일 목록·내용 해시는 같았다. | [커밋 시험 결과](../project-loop/samples/git-detection/verified/commit/result.json) |
| 미커밋 수정 | HEAD를 유지하고 추적 중인 `src/value.txt`에 공백을 추가했다. Git은 스테이징 전 수정으로 표시했고 해당 파일의 내용 해시만 바뀌었다. | [미커밋 시험 결과](../project-loop/samples/git-detection/verified/modified/result.json) |
| 신규 파일 추가 | HEAD와 추적 파일을 유지하고 `src/new.txt`를 추가했다. Git의 미추적 상태(`??`)에서도 검증 목록에 포함됐고 재검증이 읽은 입력은 1개에서 2개로 늘었다. | [신규 파일 시험 결과](../project-loop/samples/git-detection/verified/untracked/result.json) |

각 요청에서 완료 차단 시 기록한 두 해시를 첫 통과 스냅샷 및 재검증 통과 스냅샷과 각각 대조해 일치를 확인했다. 이번 보강으로 첫 버전의 전체 완료 판정은 유지된다.

### 실제 Codex 수정 반영 직후 강제 종료 — 통과

분을 초로 바꾸는 인수용 REQ-002에서 1분이 6초로 계산되는 결함을 재현했다. 실제 `gpt-6.1-sol` 호출이 종료 코드 0과 `turn.completed`를 반환하고 조정기가 응답을 소스에 반영했다. 시험 스크립트는 원자적 파일 교체 직후 첫 해시 계산에서 해당 PowerShell 프로세스를 강제 종료했다. 첫 예비 요청은 중단점을 지나 정상 반환해 강제 종료 증거에서 제외했다. [종료 지점](../project-loop/samples/repair-crash/interrupt.ps1) · [종료 시각·PID·모델 증거](../project-loop/samples/repair-crash/at-interrupt.json)

| 확인 시점 | 관찰 결과 |
| --- | --- |
| 종료 직후 | 디스크 소스와 실제 모델 응답 파일의 SHA-256이 `A984F7FA26BD…`로 일치했다. 요청 기록에는 수정 시도 1회와 `pending.kind=repair`가 남았고, 수정 후 해시와 재검증 결과는 아직 저장되지 않았다. [중단 당시 상태](../project-loop/samples/repair-crash/interrupted-state.json) |
| 새 프로세스에서 재개 | 기본 `-Resume`은 미확정 작업을 보류했다. 시험 프로세스 종료와 파일 일치를 확인한 뒤 `-Resume -ConfirmVerificationRetry`를 실행했다. 조정기는 이전 스냅샷 `CB273F4D78EE…`와 실제 `E029E317CCB3…`를 대조하고 현재 파일 검증으로 진행했다. |
| 재검증·완료 | 같은 검사에서 0·1·15·60분이 0·60·900·3,600초로 통과했다. 재개 시 관측한 스냅샷과 최종 검증 스냅샷이 같았고 소스 해시도 유지됐다. REQ-002의 총 수정 시도와 응답 파일은 각각 1건, 검사 종료 코드는 `1 → 0`, 최종 상태는 `완료`였다. [결과 요약](../project-loop/samples/repair-crash/result.json) · [요청 이력](../project-loop/runs/5607a6bf-fcea-4dac-a6cf-88a1406b0859/REQ-002.json) |

### 검증 범위의 경계

- 파일 집계의 핵심 두 검사는 통과했다. 기존 Windows 파일 재분석 지점 29개의 제외는 확인했으며 새 파일 심볼릭 링크를 만드는 보조 시험은 해당 Windows 권한이 있는 환경에서 재현할 수 있다. [파일 집계 인수 보고서](project-loop-stage6-files-acceptance.md)

## 3. 제품 요청 현황

요청 번호는 프로젝트별로 발급된다. 원본 라벨의 두 요청은 독립된 제품 백로그이며, 이번 유지보수 인수는 6단계 두 프로젝트의 기존 자식 요청에서 진행했다.

| 프로젝트 | 요청 | 현재 상태와 내용 |
| --- | --- | --- |
| 원본 라벨 관리 도구 | [REQ-002](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-002.json) | 빈 라벨을 제외한 라벨별 등장 횟수 집계. 2단계에서 접수한 독립 요청이다. |
| 원본 라벨 관리 도구 | [REQ-003](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-003.json) | 완료된 원본 REQ-001의 순서·중복 제거 기준에 대한 회귀 검증 보강. |
| 인수용 라벨 관리 도구 | [REQ-002](../project-loop/runs/4f66ea0b-03c5-4da4-91e9-d4e12f8e0810/REQ-002.json) | 완료. 연속 세 라벨 결함 재현과 회귀 증거 전달. |
| 인수용 파일 집계 도구 | [REQ-002](../project-loop/runs/20577584-5f8a-4d6c-97c1-0c6f84605ce9/REQ-002.json) | 완료. 확장자별 집계 전달 및 부모 요청에서 완료 이력 확인. |

GUI, 여러 프로젝트의 동시 실행, 상시 감시와 예약 실행은 계획서에서 정한 후속 확장 범위다.
