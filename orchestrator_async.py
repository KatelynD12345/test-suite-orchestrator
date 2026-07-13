"""Simple test suite orchestration utility."""
import json
import argparse
from pathlib import Path
import asyncio


async def run_test(
    test: dict, time_out: int = 5, semaphore: asyncio.Semaphore = None
) -> dict:
    """Run a single test command and return the result."""
    proc = None
    try:
        proc = await _create_process_with_semaphore(test["command"], semaphore)

        stdout, stderr = await asyncio.wait_for(
            proc.communicate(), timeout=test.get("timeout", time_out)
        )

        if proc.returncode != 0:
            return {
                "status": "failed",
                "output": stdout.decode().strip(),
                "error": stderr.decode().strip(),
            }
        return {
            "status": "passed",
            "output": stdout.decode().strip(),
            "error": stderr.decode().strip(),
        }
    except asyncio.TimeoutError:
        if proc and proc.returncode is None:
            proc.kill()
            await proc.wait()
        return {"status": "timeout", "output": "", "error": ""}
    except Exception as e:
        return {"status": "failed", "output": "", "error": str(e).strip()}


async def _create_process_with_semaphore(
    command: list, semaphore: asyncio.Semaphore
) -> asyncio.subprocess.Process:
    if semaphore:
        async with semaphore:
            return await asyncio.create_subprocess_exec(
                *command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
    else:
        return await asyncio.create_subprocess_exec(
            *command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )


async def run_tests_in_parallel(
    tests: list, timeout: int = 5, max_workers: int = 4
) -> dict:
    """Run multiple tests in parallel and return a dictionary of results."""
    semaphore = asyncio.Semaphore(max_workers)

    async with asyncio.TaskGroup() as tg:
        task_map = {
            (test.get("name") or f"test_{id(test)}"): tg.create_task(
                run_test(test, timeout, semaphore)
            )
            for test in tests
        }
    return {name: task.result() for name, task in task_map.items()}


async def run_tests_sequentially(tests: list, timeout: int = 5) -> dict:
    """Run multiple tests sequentially and return a dictionary of results."""
    results = {}
    for test in tests:
        name = test.get("name") or f"test_{id(test)}"
        results[name] = await run_test(test, time_out=timeout)
    return results


def write_to_file(data, path):
    """Write test results to a JSON file."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error writing to file {path}: {e}")


async def main():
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
        results = await run_tests_in_parallel(
            tests, timeout=default_timeout, max_workers=args.max_workers
        )
    else:
        results = await run_tests_sequentially(tests, timeout=default_timeout)

    if output_path:
        write_to_file(results, output_path)
    else:
        print("Results: ")
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
