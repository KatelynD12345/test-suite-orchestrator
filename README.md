# Test Suite Orchestrator

## Overview

A Python-based tool for executing and managing test cases defined in a configuration file.

The orchestrator runs commands, captures results, and produces structured output for further analysis. It supports both sequential and parallel execution.

The project also includes an alternative asyncio-based implementation to explore different concurrency models.

This project demonstrates:
- Config-driven execution of test workloads
- Parallel processing using ThreadPoolExecutor
- Command execution using subprocess
- Timeout and error handling
- Structured JSON result aggregation
- Unit testing with pytest and mocking (monkeypatch)

---

## Features

- Execute multiple tests defined in a JSON configuration
- Support per-test timeout values
- Capture stdout and stderr for each test
- Handle failures and timeouts gracefully
- Output results in structured JSON format
- Fully testable design using mocking
- Optional async implementation using modern Python concurrency (`asyncio`)

---

## Example Configuration

```json
{
  "tests": [
    {
      "name": "success_test",
      "command": ["echo", "Hello"],
      "timeout": 2
    },
    {
      "name": "failure_test",
      "command": ["false"],
      "timeout": 2
    }
  ]
}
```

---

## Usage

### Run tests sequentially

```bash
python orchestrator.py \
  --config config_example.json
```

---

### Run tests in parallel

```bash
python orchestrator.py \
  --config config_example.json \
  --parallel \
  --max-workers 4
```

---

### Save results to a file

```bash
python orchestrator.py \
  --config config_example.json \
  --output results.json
```

---

## Example Output

```json
{
  "success_test": {
    "status": "passed",
    "output": "Hello",
    "error": ""
  },
  "failure_test": {
    "status": "failed",
    "output": "",
    "error": "error message"
  }
}
```

---
## Async Implementation

An alternative asynchronous implementation is provided in `orchestrator_async.py`.

This version uses:
- `asyncio` subprocess APIs for non-blocking execution
- `TaskGroup` for structured concurrency
- `Semaphore` to limit concurrent tasks

### Comparison

| Approach | Advantages | Trade-offs |
|---------|-----------|------------|
| ThreadPoolExecutor (main version) | Simpler, easier to test, clearer control flow | Less scalable at very high concurrency |
| asyncio (alternative version) | More scalable, modern concurrency model | More complex, harder to test and debug |

---

## Project Structure

```
test-suite-orchestrator/
├── orchestrator.py
├── orchestrator_async.py
├── config_example.json
├── README.md
├── requirements.txt
├── .gitignore
└── tests/
    ├── test_orchestrator.py
    └── test_async_smoke.py
```

---

## Running Tests

Install dependencies:

```bash
pip install -r requirements.txt
```

Run tests:

```bash
pytest
```

---

## Testing Approach

This project uses `pytest` and `monkeypatch` to:

- Mock subprocess execution
- Simulate success, failure, and timeout scenarios
- Test both sequential and parallel execution paths
- Validate CLI argument handling and error cases

An additional async smoke test validates the asynchronous implementation using real subprocess execution without duplicating the full test suite.

---

## What This Project Demonstrates
- Designing config-driven systems
- Building command orchestration workflows
- Implementing safe parallel execution
- Handling subprocess failures and timeouts
- Using mocking to isolate external dependencies
- Writing comprehensive and maintainable test suites
- Evaluating different parallel execution methods (threading and async)

---

## Future Improvements

- Retry logic for failed tests
- Logging and verbosity levels
- Additional formats (HTML, CSV, etc.)
