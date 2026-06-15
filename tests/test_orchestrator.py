import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
import subprocess
import json
import orchestrator


def test_run_test_success(monkeypatch):
    """Test that run_test returns correct output for a successful command."""

    class MockResult:
        def __init__(self):
            self.returncode = 0
            self.stdout = "Test passed"
            self.stderr = ""

    def mock_run(*args, **kwargs):
        return MockResult()
    
    monkeypatch.setattr(orchestrator, "run", mock_run)

    test = {
        "name": "test_success", 
        "command": ["echo", "Test passed"]
        }

    result = orchestrator.run_test(test)

    assert result["status"] == "passed"
    assert result["output"] == "Test passed"
    assert result["error"] == ""


def test_run_test_failure(monkeypatch):
    """Test that run_test returns correct output for a failing command."""

    class MockResult:
        def __init__(self):
            self.returncode = 1
            self.stdout = ""
            self.stderr = "Test failed"

    def mock_run(*args, **kwargs):
        raise subprocess.CalledProcessError(
            returncode=1, 
            cmd=args[0], 
            output="", 
            stderr="error: Test failed"
            )
    
    monkeypatch.setattr(orchestrator, "run", mock_run)

    test = {
        "name": "test_failure", 
        "command": ["false"]
        }

    result = orchestrator.run_test(test)

    assert result["status"] == "failed"
    assert result["output"] == ""
    assert result["error"] == "error: Test failed"
    
def test_run_test_timeout(monkeypatch):
    """Test that run_test returns correct output for a command that times out."""

    def mock_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(
            cmd=args[0], 
            timeout=kwargs.get("timeout", 5)
            )
    
    monkeypatch.setattr(orchestrator, "run", mock_run)

    test = {
        "name": "test_timeout", 
        "command": ["sleep", "10"]
        }

    result = orchestrator.run_test(test)

    assert result["status"] == "timeout"
    assert result["output"] == ""
    assert result["error"] == ""


def test_run_test_custom_timeout(monkeypatch):
    """Ensure that per-test timeout values are respected by run_test."""

    def mock_run(*args, **kwargs):
        # Check that the timeout value passed to run() correctly
        assert kwargs.get("timeout") == 10
        
        class Result:
            stdout = "OK\n"
            stderr = ""
        return Result()

    monkeypatch.setattr(orchestrator, "run", mock_run)

    test = {
        "name": "timeout override", 
        "command": ["echo", "OK"], 
        "timeout": 10
        }

    result = orchestrator.run_test(test)

    assert result["status"] == "passed"
    assert result["output"] == "OK"
    assert result["error"] == ""

def test_run_tests_in_parallel(monkeypatch):
    """Test that run_tests_in_parallel correctly runs multiple tests in parallel."""
    test1 = {"name": "test1", "command": ["echo", "Test 1"]}
    test2 = {"name": "test2", "command": ["echo", "Test 2"]}

    def mock_run(*args, **kwargs):
        class Result:
            stdout = args[0][1] + "\n"  # Return the second argument as output
            stderr = ""
        return Result()

    monkeypatch.setattr(orchestrator, "run", mock_run)

    results = orchestrator.run_tests_in_parallel([test1, test2], timeout=5, max_workers=2)

    assert results["test1"]["status"] == "passed"
    assert results["test1"]["output"] == "Test 1"
    assert results["test1"]["error"] == ""

    assert results["test2"]["status"] == "passed"
    assert results["test2"]["output"] == "Test 2"
    assert results["test2"]["error"] == ""

def test_run_tests_sequentially(monkeypatch):
    """Test that run_tests_sequentially correctly runs multiple tests sequentially."""
    test1 = {"name": "test1", "command": ["echo", "Test 1"]}
    test2 = {"name": "test2", "command": ["echo", "Test 2"]}

    def mock_run(*args, **kwargs):
        class Result:
            stdout = args[0][1] + "\n"  # Return the second argument as output
            stderr = ""
        return Result()

    monkeypatch.setattr(orchestrator, "run", mock_run)

    results = orchestrator.run_tests_sequentially([test1, test2], timeout=5)

    assert results["test1"]["status"] == "passed"
    assert results["test1"]["output"] == "Test 1"
    assert results["test1"]["error"] == ""

    assert results["test2"]["status"] == "passed"
    assert results["test2"]["output"] == "Test 2"
    assert results["test2"]["error"] == ""

def test_write_to_file(tmp_path):
    """Test that write_to_file correctly writes JSON data to a file."""
    data = {"test": "value"}
    output_path = tmp_path / "output.json"
    
    orchestrator.write_to_file(data, output_path)
    
    assert output_path.exists()
    assert json.loads(output_path.read_text()) == data

def test_write_to_file_error(monkeypatch, tmp_path):
    """Test that write_to_file handles file writing errors gracefully."""
    def mock_open(*args, **kwargs):
        raise IOError("Mocked file write error")
    
    monkeypatch.setattr("builtins.open", mock_open)
    
    data = {"test": "value"}
    output_path = tmp_path / "output.json"
    
    orchestrator.write_to_file(data, output_path)

def test_main_no_config(monkeypatch):
    """Test that main() handles missing config file gracefully."""
    def mock_print(msg):
        assert "does not exist" in msg
    
    monkeypatch.setattr("builtins.print", mock_print)
    monkeypatch.setattr(
        sys,
        "argv",
        ["prog", "--config", "does_not_exist.json"]
    )
    orchestrator.main()

def test_main_invalid_config(monkeypatch, tmp_path):
    """Test that main() handles invalid config file gracefully."""
    invalid_config_path = tmp_path / "invalid_config.json"
    invalid_config_path.write_text("This is not valid JSON")
    
    def mock_print(msg):
        assert "Expecting value" in msg  # JSON decode error message
    
    monkeypatch.setattr("builtins.print", mock_print)
    
    monkeypatch.setattr(
        sys,
        "argv",
        ["prog", "--config", str(invalid_config_path)]
    )

    orchestrator.main()

def test_main_valid_config(monkeypatch, tmp_path):
    """Test that main() processes a valid config file correctly."""
    config = {
        "tests": [
            {"name": "test_echo", "command": ["echo", "Hello, World!"]}
        ]
    }

    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps(config))
    
    output_path = tmp_path / "results.json"

    def mock_run_test(test, timeout=5, attempts=1):
        return {
            "status": "passed",
            "output": "Hello, World!",
            "error": "",
            "attempts": attempts

        }
    monkeypatch.setattr(orchestrator, "run_test", mock_run_test)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "prog", 
            "--config", 
            str(config_path), 
            "--output", str(output_path)
        ]
    )
    
    orchestrator.main()
    
    assert output_path.exists()
    summary = json.loads(output_path.read_text())
    assert summary["summary"]["total"] == 1
    assert summary["summary"]["passed"] == 1
    assert summary["results"]["test_echo"]["status"] == "passed"
    assert summary["results"]["test_echo"]["output"] == "Hello, World!"
