# 6단계 인수 결과 — 라벨 관리 도구

**통과 · 2026-12-03.** 공백과 대소문자가 다른 세 라벨을 입력하자 도구가 중복을 제거하고 첫 등장 순서대로 `beta`, `alpha`를 출력했다. 기존 라벨 관리 도구의 설계 v1, 구현, 검증 명령을 인수용 프로젝트에 적용했다. 최종 소스의 SHA-256은 원본과 일치했다. [원본 요청](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-001.json) · [인수본 구현](../project-loop/samples/stage6/labels/src/normalize-labels.ps1)

## 접수부터 전달까지

조정기로 인수용 프로젝트를 등록하고 `REQ-001`을 새로 접수했다. 설계 등록 → v1 시험 승인 → 구현 시작 → 검증 통과 → 완료를 차례로 실행했다. 시험 승인은 이 프로젝트 ID에 귀속된다. 검증 전후와 전달 직전의 제품 파일 목록·해시가 일치했다. [접수·승인·실행 기록](../project-loop/runs/4f66ea0b-03c5-4da4-91e9-d4e12f8e0810/REQ-001.json)

| 인수 항목 | 실제 증거 |
| --- | --- |
| 양끝 공백 제거, 소문자 변환, 중복 제거, 순서 보존 | `['  Beta ', 'ALPHA', ' beta']` → `['beta', 'alpha']` |
| 조정기에서 프로젝트 검사 실행 | `verify-labels.ps1 -Case Order`가 `PASS Order [beta,alpha]`를 출력하고 종료 코드 0 반환 |
| 완료 판정 | 설계 v1 해시 `57E832DA8A83…`, 마지막 통과 스냅샷 `65B6F7EA180B…`, 요청 상태 `완료` |

파일 집계 도구와 같은 [PowerShell 조정기](../project-loop/scripts/loop.ps1)와 절차 버전 `1.0`을 사용했다. 조정기 진입 파일의 SHA-256은 `F7C817A1372BAACFB3EF931BD3C36830B94FC9A6A3ED1B0D17C548E691B1CEFE`다. 프로젝트별 설정과 검증 명령은 인수 기록에 남아 있다. [프로젝트 설정](../project-loop/samples/stage6/labels/loop.config.json) · [파일 집계 도구 인수 결과](project-loop-stage6-files-acceptance.md)

## 직접 실행

PowerShell 7.5 이상에서 아래 명령을 실행한다. 첫 명령의 출력은 두 줄이며, 두 번째 명령은 같은 기준을 검사한다.

```powershell
Set-Location 'C:\DEV\project-loop\samples\stage6\labels'
& ./src/normalize-labels.ps1 -Labels @('  Beta ', 'ALPHA', ' beta')
pwsh -NoProfile -File ./tests/verify-labels.ps1 -Case Order
```

## 범위와 후속 요청

이번 판정은 v1의 정규화·순서 보존 기준에 적용된다. 빈 문자열 제거는 별도 설계 범위다. 같은 라벨이 세 번 연속 등장하는 경우의 회귀 검증 보강을 인수 프로젝트의 `REQ-002`로 접수했다. 양방향 이력 조회에서 후속 요청과 완료된 v1 검증 결과의 연결을 확인했다. [인수 후속 요청](../project-loop/runs/4f66ea0b-03c5-4da4-91e9-d4e12f8e0810/REQ-002.json) · [기존 라벨 프로젝트의 유지보수 요청](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-003.json)
