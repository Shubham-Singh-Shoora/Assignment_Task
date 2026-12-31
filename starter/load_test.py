import statistics
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import urlopen

URL = "http://127.0.0.1:8080/health"
TOTAL_REQUESTS = 100
WORKERS = 5


def request_once():
    started = time.perf_counter()
    try:
        with urlopen(URL, timeout=3) as response:
            status = response.status
            response.read()
        elapsed_ms = (time.perf_counter() - started) * 1000
        return status, elapsed_ms, None
    except Exception as error:
        elapsed_ms = (time.perf_counter() - started) * 1000
        return None, elapsed_ms, str(error)


def main():
    results = []

    with ThreadPoolExecutor(max_workers=WORKERS) as executor:
        futures = [
            executor.submit(request_once)
            for _ in range(TOTAL_REQUESTS)
        ]

        for future in as_completed(futures):
            results.append(future.result())

    latencies = sorted(result[1] for result in results)
    successful = sum(1 for result in results if result[0] == 200)
    errors = [result for result in results if result[0] != 200]

    p95_index = max(0, int(len(latencies) * 0.95) - 1)

    print(f"URL: {URL}")
    print(f"Requests: {TOTAL_REQUESTS}")
    print(f"Workers: {WORKERS}")
    print(f"Successful: {successful}")
    print(f"Errors: {len(errors)}")
    print(f"Average latency: {statistics.mean(latencies):.2f} ms")
    print(f"P95 latency: {latencies[p95_index]:.2f} ms")
    print(f"Minimum latency: {min(latencies):.2f} ms")
    print(f"Maximum latency: {max(latencies):.2f} ms")

    if errors:
        print("First error:", errors[0][2])
        raise SystemExit(1)


if __name__ == "__main__":
    main()