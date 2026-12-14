from fast_stats import count_slow


def main():
  response_times_ms = [80, 1200, 450, 2100]
  threshold_ms = 1000

  slow_count = count_slow(response_times_ms, threshold_ms)

  # 같은 기준으로 계산해 Rust 함수의 결과를 확인해요.
  expected = sum(ms > threshold_ms for ms in response_times_ms)
  assert slow_count == expected, f"Rust 결과 {slow_count}, Python 결과 {expected}"

  print(f"전체 요청: {len(response_times_ms)}건")
  print(f"{threshold_ms}ms 초과: {slow_count}건")


if __name__ == "__main__":
  main()