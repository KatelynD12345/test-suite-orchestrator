"""Simple test suite orchestration utility."""
import json
from subprocess import run, TimeoutExpired, CalledProcessError
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed


def run_test(test: dict, timeout: int = 5, attempts: int = 1) -> dict:
    """Run a single test command and return the result."""

    last_result = None
    attempts = test.get("attempts", attempts)

    for attempt in range(attempts):
        try:
            result = run(
                test["command"],
                capture_output=True,
                text=True,
                timeout=test.get("timeout", timeout),
                check=True,
            )
            return {
                "status": "passed",
                "output": result.stdout.strip(),
                "error": result.stderr.strip(),
                "attempts": attempt + 1,
            }
        except TimeoutExpired as e:
            last_result = {
                "status": "timeout",
                "output": e.stdout.strip() if e.stdout else "",
                "error": e.stderr.strip() if e.stderr else "",
            }
        except CalledProcessError as e:
            last_result = {
                "status": "failed",
                "output": e.output.strip() if e.output else "",
                "error": e.stderr.strip() if e.stderr else "",
            }
        except Exception as e:
            last_result = {"status": "failed", "output": "", "error": str(e).strip()}
        if attempt < attempts - 1:
            continue
        if last_result is not None:
            last_result["attempts"] = attempts
            return last_result
        return {
            "status": "failed",
            "output": "",
            "error": "Unknown error",
            "attempts": attempts,
        }


def run_tests_in_parallel(
    tests: list, timeout: int = 5, max_workers: int = 4, attempts: int = 1
) -> dict:
    """Run multiple tests in parallel and return a dictionary of results."""

    results = {}
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(run_test, test, timeout, attempts): test for test in tests
        }
        for future in as_completed(futures):
            test = futures[future]
            name = test.get("name") or f"test_{id(test)}"
            try:
                results[name] = future.result()
            except Exception as e:
                results[name] = {
                    "status": "failed",
                    "output": "",
                    "error": str(e).strip(),
                }
    return results


def run_tests_sequentially(tests: list, timeout: int = 5, attempts: int = 1) -> dict:
    """Run multiple tests sequentially and return a dictionary of results."""
    results = {}
    for test in tests:
        name = test.get("name") or f"test_{id(test)}"
        results[name] = run_test(test, timeout=timeout, attempts=attempts)
    return results


def write_to_file(data, path) -> None:
    """Write test results to a JSON file."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error writing to file {path}: {e}")


def generate_summary(results: dict) -> dict:
    """Generate a summary of the test results."""
    summary = {
        "total": len(results),
        "passed": sum(1 for result in results.values() if result["status"] == "passed"),
        "failed": sum(1 for result in results.values() if result["status"] == "failed"),
        "timeout": sum(
            1 for result in results.values() if result["status"] == "timeout"
        ),
    }
    return summary


def main():
    parser = argparse.ArgumentParser(description="Test Suite Orchestrator")
    parser.add_argument(
        "--config", required=True, help="Path to the test configuration JSON file"
    )
    parser.add_argument(
        "--timeout", type=int, default=5, help="Default timeout for tests in seconds"
    )
    parser.add_argument("--output", help="Path to save the test results (JSON file)")
    parser.add_argument("--parallel", action="store_true", help="Run tests in parallel")
    parser.add_argument(
        "--max-workers",
        type=int,
        default=4,
        help="Maximum number of parallel workers (only used with --parallel)",
    )
    parser.add_argument(
        "--attempts",
        type=int,
        default=1,
        help="Number of attempts for each test in case of failure or timeout",
    )
    args = parser.parse_args()
    config_path = Path(args.config)
    default_timeout = args.timeout
    output_path = Path(args.output) if args.output else None

    if not config_path.is_file():
        print(f"Error: Config file {config_path} does not exist.")
        return

    try:
        with open(config_path, encoding="utf-8") as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error parsing config file: {e}")
        return

    results = {}
    tests = config.get("tests", [])

    if not tests:
        print("No tests found in the config file.")
        return

    if args.parallel:
        results = run_tests_in_parallel(
            tests,
            timeout=default_timeout,
            max_workers=args.max_workers,
            attempts=args.attempts,
        )
    else:
        results = run_tests_sequentially(
            tests, timeout=default_timeout, attempts=args.attempts
        )

    summary_results = generate_summary(results)
    final_output = {
        "summary": summary_results,
        "results": results,
    }

    if output_path:
        write_to_file(final_output, output_path)
        print(f"Results written to {output_path}")
    else:
        print(json.dumps(final_output, indent=2))


if __name__ == "__main__":
    main()
