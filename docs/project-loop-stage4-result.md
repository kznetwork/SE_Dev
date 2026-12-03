# 4단계 결과 — 원본 REQ-001

2026-12-03에 사용자 확인을 받아 원본 설계 v1을 승인했다. 설계 해시는 `57E832DA8A833D88FEADABF63D4C78D74E7FD1816166F24420FEA58FB2302C56`이다. 최종 단계는 **완료**다. 조정기가 실행한 검증 세 건과 완료 보류 한 건은 원본 요청 기록에서 확인할 수 있다. [승인·수정·검증 이력](../project-loop/runs/bb4bbad5-90be-4817-8c11-8b2718e7114e/REQ-001.json)

| 순서 | 실행 결과 | 종료 코드 | 프로젝트 스냅샷 SHA-256 앞 12자리 |
| --- | --- | --- | --- |
| 1. 최초 검증 | 공백과 대소문자를 정리했지만 중복이 남아 실제 출력이 `[beta,alpha,beta]`였다. | 1 | `1FBEB5DD0189` |
| 2. Codex 수정 후 재검증 | 실패 출력과 현재 소스를 받은 Codex가 이미 본 라벨을 건너뛰도록 수정했다. 결과는 기대값 `[beta,alpha]`와 일치했다. | 0 | `8A5A50D8B141` |
| 3. 소스 변경 후 완료 시도 | 문자열 비교 방식을 `StringComparer.Ordinal`로 명시했다. 이전 검증의 해시와 달라져 완료 명령이 요청을 **재검증 필요**로 돌렸다. | 1 | `27F94DCCCF63` |
| 4. 변경본 재검증 및 완료 | 같은 검사에서 다시 `[beta,alpha]`를 확인했다. 완료 명령이 현재 스냅샷과 마지막 통과 기록의 일치를 확인했다. | 각각 0 | `27F94DCCCF63` |

검증 명령은 세 번 모두 제품 폴더에서 실행한 `pwsh -NoProfile -File tests/verify-labels.ps1 -Case Order`였다. 테스트 파일의 SHA-256도 세 번 모두 같았다. [최종 구현](../project-loop/samples/stage2/src/normalize-labels.ps1) · [검증 코드](../project-loop/samples/stage2/tests/verify-labels.ps1)

## 실행 방법과 확인된 조건

구현 단계에서 조정기의 `-Run`은 승인된 설계의 검증 명령을 실행한다. 코드 검증이 실패하면 작업·설계·실패 증거·현재 소스를 Codex에 전달하고, 지정된 소스 파일에 수정 응답을 반영한 뒤 다시 검사한다. `-Complete`는 별도 명령이며 마지막 통과 증거와 현재 파일 목록·내용 해시를 대조한다. 이 샘플은 Git 저장소가 아니므로 파일 스냅샷으로 식별했다.

이번 실행에서는 기본 샌드박스에서 첫 Codex 호출이 Windows 액세스 거부 오류 5로 종료됐다. 승인된 사용자 계정 실행으로 `-Repair`만 재시도해 같은 실패 증거를 전달했고, 모델의 셸 권한은 읽기 전용으로 유지했다. 이후 검증과 완료 명령은 기본 샌드박스에서 실행했다. 이 결과로 확인한 범위는 권한 재시도를 포함한 실행 흐름이다.

샘플 설정은 검증 및 수정 시도 각각 최대 8회, 같은 실패 최대 3회, 경과 시간 최대 1,800초다. 이번 시험은 한도 안에서 완료됐다. [실행 설정](../project-loop/samples/stage2/loop.config.json)

저장된 결과를 다시 조회하려면 작업공간 루트에서 아래 명령을 실행한다.

```powershell
pwsh -NoProfile -File project-loop/scripts/loop.ps1 -Show -ProjectPath project-loop/samples/stage2 -RequestId REQ-001
```
