# 6단계 인수 결과 — 파일 집계 도구

**통과 · 2026-12-03.** 지정한 폴더 바로 아래의 일반 파일을 세어 파일 수와 총 바이트를 JSON으로 출력하는 PowerShell 명령을 구현했다. 3바이트·5바이트 파일과 하위 폴더가 있는 예제의 결과는 `{"fileCount":2,"totalBytes":8}`이었다. [구현](../project-loop/samples/stage6/files/src/summarize-files.ps1) · [검증 코드](../project-loop/samples/stage6/files/tests/verify-files.ps1)

## 접수부터 전달까지

라벨 도구와 같은 조정기로 파일 집계 프로젝트를 등록하고 `REQ-001`을 접수했다. 설계 등록 → v1 시험 승인 → 구현 시작 → 검증 통과 → 완료를 차례로 실행했다. 조정기가 두 검사를 실행해 각 명령과 출력·종료 코드를 저장했다. 완료 후 현재 파일을 다시 읽어 마지막 통과 스냅샷과 일치하는지 확인했다. [접수·승인·실행 기록](../project-loop/runs/20577584-5f8a-4d6c-97c1-0c6f84605ce9/REQ-001.json)

| 인수 기준 | 입력 | 실제 출력 | 종료 코드 |
| --- | --- | --- | --- |
| 바로 아래 일반 파일만 집계 | 3바이트 파일, 5바이트 파일, 파일이 든 하위 폴더 | `PASS Direct {"fileCount":2,"totalBytes":8}` | 0 |
| 빈 폴더 처리 | 검사 시 생성한 빈 임시 폴더 | `PASS Empty {"fileCount":0,"totalBytes":0}` | 0 |

Windows 파일 재분석 지점 제외도 보조 검사로 확인했다. 기존 파일 재분석 지점 29개와 일반 파일 0개가 있는 폴더에서 집계 결과는 0개·0바이트였다. 새 파일 심볼릭 링크를 만드는 별도 시험은 Windows 권한 제한으로 수행하지 못했다.

공통 절차 버전은 `1.0`, 조정기 진입 파일의 SHA-256은 `F7C817A1372BAACFB3EF931BD3C36830B94FC9A6A3ED1B0D17C548E691B1CEFE`다. 파일 집계 설계 v1의 해시는 `2F63912067BC…`, 최종 제품 스냅샷은 `EE19B356211B…`다. [공통 조정기](../project-loop/scripts/loop.ps1) · [프로젝트 설정](../project-loop/samples/stage6/files/loop.config.json) · [라벨 관리 도구 인수 결과](project-loop-stage6-labels-acceptance.md)

## 직접 실행

PowerShell 7.5 이상에서 `-Directory`에 집계할 폴더 경로를 전달한다. 예제 폴더로 제품 출력과 두 검사를 재현할 수 있다.

```powershell
Set-Location 'C:\DEV\project-loop\samples\stage6\files'
pwsh -NoProfile -File ./src/summarize-files.ps1 -Directory ./example
pwsh -NoProfile -File ./tests/verify-files.ps1 -Case Direct
pwsh -NoProfile -File ./tests/verify-files.ps1 -Case Empty
```

## 범위와 후속 요청

집계 깊이는 한 단계이며 파일 수와 논리적 길이의 바이트 합계를 제공한다. 확장자별 집계는 출력 형식이 달라지는 변경이어서 `REQ-002`로 접수했다. 양방향 이력 조회에서 이전 설계 v1과 두 검사의 결과가 이 요청에 연결되는지 확인했다. [인수 후속 요청](../project-loop/runs/20577584-5f8a-4d6c-97c1-0c6f84605ce9/REQ-002.json)
