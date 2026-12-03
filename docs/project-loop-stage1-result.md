# 1단계 샘플 실행 결과

2026-12-03에 Windows에서 Codex CLI 0.160.1과 PowerShell로 REQ-001을 실행했다. 사용자 계정으로 CLI를 시작하고 지원 모델을 지정한 조건에서 모델 요청과 독립 검증이 모두 통과했다. 기본 샌드박스에서의 무인 실행은 미검증 상태로 남는다.

## 요청과 판정

입력 `["  Beta ", "ALPHA", " beta"]`의 양끝 공백을 제거하고 소문자로 변환한 뒤, 처음 나타난 순서대로 중복을 제거하는 요청이다. CLI가 기록한 최종 응답과 JSONL의 마지막 모델 메시지에서 요청 ID `REQ-001`, 입력 수 `3`, 결과 `["beta","alpha"]`를 각각 확인했다. 마지막 이벤트는 `turn.completed`였다.

| 시도 | 실행 조건 | 관찰 결과 | CLI 종료 코드 |
| --- | --- | --- | --- |
| 1 | 기본 샌드박스, 기본 모델 | CLI 내부 서버 초기화에서 액세스 거부 오류 5 발생 | 1 |
| 2 | 승인된 사용자 계정 실행, 기본 모델 | 서비스가 계정에서 지원하지 않는 모델 `gpt-6.2-sol`에 HTTP 400 반환 | 1 |
| 3 | 같은 계정, 이번 호출에만 `-m gpt-6.1-sol` 지정 | 구조화된 응답과 완료 이벤트 저장 | 0 |

세 시도 모두 모델 셸 권한은 `read-only`로 지정했다. 파일 기록은 CLI의 최종 응답 저장 옵션과 PowerShell 출력 리디렉션으로 확인했다.

## 검증 기록

- 작업 폴더는 `C:\DEV\project-loop\samples\stage1`이다. 여기서 `pwsh -NoProfile -File ./verify.ps1 -EventFile model.events.jsonl`을 실행한 결과는 PASS, 종료 코드는 0이다. [검증 출력](../project-loop/samples/stage1/verify.log)
- 최종 응답 파일의 SHA-256은 `86E00EAB9690250BCD17C8E1566A910508B222FEE53D3B0390F252AF23BC1F7E`이다. [최종 응답](../project-loop/samples/stage1/final.json) · [성공 이벤트](../project-loop/samples/stage1/model.events.jsonl)
- 동일한 요청을 재현할 때 사용할 입력과 출력 형식을 보관했다. [요청 원문](../project-loop/samples/stage1/request.txt) · [응답 스키마](../project-loop/samples/stage1/response.schema.json)
