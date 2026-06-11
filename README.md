# Test Suite Orchestrator

## Overview

A Python-based tool for executing and managing test cases defined in a configuration file.

The orchestrator runs commands, captures results, and produces structured output for further analysis. It supports both sequential and parallel execution.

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

## Project Structure

```
test-suite-orchestrator/
├── orchestrator.py
├── config_example.json
├── README.md
├── requirements.txt
├── .gitignore
└── tests/
    └── test_orchestrator.py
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

---

## What This Project Demonstrates
- Designing config-driven systems
- Building command orchestration workflows
- Implementing safe parallel execution
- Handling subprocess failures and timeouts
- Using mocking to isolate external dependencies
- Writing comprehensive and maintainable test suites

---

## Future Improvements

- Retry logic for failed tests
- Logging and verbosity levels
- Additional formats (html, csv, etc.)
