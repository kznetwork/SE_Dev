# 5단계 결과 — 중단·재개와 유지보수

2026-12-03에 별도 시험 프로젝트의 PowerShell 프로세스 트리를 검증 도중 종료했다. 재개 시 파일 변경을 감지했고, 동시 재개 두 건 중 한 건만 검증을 실행했다. 원본 라벨 관리 프로젝트에는 완료된 REQ-001을 참조하는 유지보수 요청 REQ-003을 접수했다.

## 실제 중단과 재개

시험용 검증 명령 A와 B는 각각 제품의 입력 파일을 읽고, 실행할 때마다 제품 폴더 밖의 호출 기록에 자신의 이름을 추가했다. 이 기록을 조정기의 상태 파일과 독립적으로 비교했다.

| 시점 | 관찰 결과 |
| --- | --- |
| A·B 검증 통과 후 일시 중단 | 중단 시 파일 목록과 해시를 저장했다. 이후 입력 파일 내용을 변경했다. |
| 첫 재개 | 기록된 스냅샷 `6177E1F7F7D4…`와 실제 `05F99061256B…`가 달라 A·B 검증을 다시 시작했다. |
| B 실행 도중 강제 종료 | A의 성공 결과와 B의 실행 시작이 디스크에 남았다. B의 종료 코드는 미확정이었다. |
| 기본 재개 명령 | 미확정 작업의 다음 조치를 기록하고 종료 코드 1로 보류했다. 추가 호출은 0건이었다. |
| 종료 확인 후 두 프로세스에서 동시 재개 | 한 프로세스가 요청 잠금을 확보해 B만 한 번 다시 실행하고 완료했다. 다른 프로세스는 잠금 오류로 종료했다. 종료 코드는 각각 0과 1이었다. |
| 완료 후 재개 명령 | 완료된 요청을 건너뛰었다. 호출 기록의 최종 순서는 **A, B / A, B(중단) / B(재시도)**였다. |

조정기는 각 검증 명령 실행 전과 결과 수집 후 상태 파일을 원자적으로 교체한다. 재개 시 현재 승인·설계 해시를 대조하고, 시험 대상의 파일 스냅샷이 같을 때 이미 성공한 명령을 건너뛴다. 잠금은 재개 판단부터 검증과 완료 기록까지 유지한다. [시험 요청 상태와 대조 기록](../project-loop/runs/d0c6aa74-3f26-4585-a4f5-62ea327911e5/REQ-001.json) · [동시 실행 출력](../project-loop/samples/stage5/verified/race.json) · [호출 기록](../project-loop/samples/stage5/verified/calls.txt) · [검증 로그](../project-loop/samples/stage5/verify.log)

## 유지보수 요청과 이전 이력

REQ-003의 목적은 기존 라벨 순서·중복 제거 기준에 대한 회귀 검증 보강이다. 접수 시 원본 REQ-001의 프로젝트 ID, 요청 ID, 설계 버전·해시와 완료 시각을 연결했다. REQ-003에서 조회한 이전 설계는 v1이며, 세 검증의 종료 코드는 순서대로 **1, 0, 0**이었다. 반대 방향으로도 원본의 후속 요청 목록에서 REQ-003을 확인했다. [유지보수 요청](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-003.json) · [원본 설계·승인·수정·검증 기록](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-001.json)

작업공간 루트에서 이전 이력과 후속 요청을 각각 조회할 수 있다.

```powershell
$loop = 'project-loop/scripts/loop.ps1'
$project = 'project-loop/samples/stage2'
pwsh -NoProfile -File $loop -Show -WithHistory -ProjectPath $project -RequestId REQ-003
pwsh -NoProfile -File $loop -Show -WithHistory -ProjectPath $project -RequestId REQ-001
```

## 재개 명령 사용 조건

- `-Pause`는 명령 사이의 중단 지점을 저장한다. 프로세스 강제 종료 시에는 마지막으로 디스크에 저장한 명령 단위 기록을 사용한다.
- `-Resume`은 기록을 대조해 다음 단계로 진행한다. 실행 중이던 작업의 종료 여부가 불명확하면 이전 프로세스 종료와 파일 상태를 먼저 확인하고 `-Resume -ConfirmVerificationRetry`로 검증 재시도를 지정한다.
- 시험을 반복하려면 PowerShell 7.5 이상에서 `pwsh -NoProfile -File project-loop/samples/stage5/verify.ps1 -TestDirectory project-loop/samples/stage5/recheck`를 실행한다. 매번 새 시험 경로를 지정한다.
