# 파일 집계 도구 유지보수 결과

**REQ-002 완료.** 사용자 승인을 받은 변경 설계 v1에 따라 JSON의 기존 `fileCount`와 `totalBytes`를 유지하고 `byExtension`을 추가했다. 집계 범위는 지정 폴더 바로 아래의 일반 파일이다. [설계](../project-loop/samples/maintenance/files-change.json) · [구현](../project-loop/samples/stage6/files/src/summarize-files.ps1)

| 검사 | 확인한 결과 | 종료 코드 |
| --- | --- | --- |
| Direct | 하위 폴더를 제외한 기존 예제의 전체 합계가 2개·8바이트로 유지됐다. | 0 |
| Empty | 빈 폴더의 전체 합계가 0개·0바이트였다. | 0 |
| Extensions | `a.TXT`와 `b.txt`는 `.txt` 2개·8바이트, `archive.tar.GZ`는 `.gz` 1개·4바이트, `README`는 `(none)` 1개·2바이트였다. 그룹 합계는 전체 4개·14바이트와 일치했고 빈 폴더의 그룹은 빈 JSON 객체였다. | 0 |

작업공간 루트에서 예제를 실행하면 `byExtension[".txt"]`에 파일 수 2와 바이트 합계 8이 표시된다.

```powershell
pwsh -NoProfile -File project-loop/samples/stage6/files/src/summarize-files.ps1 -Directory project-loop/samples/stage6/files/example
```

승인 버전·해시와 세 명령의 실제 출력은 유지보수 요청에 보관했다. [REQ-002 완료 기록](../project-loop/runs/20577584-5f8a-4d6c-97c1-0c6f84605ce9/REQ-002.json) · [확장자별 회귀 검사](../project-loop/samples/stage6/files/tests/verify-extensions.ps1)
