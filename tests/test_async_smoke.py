import asyncio
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import orchestrator_async


def test_async_basic():
    async def _run():

        tests = [
            {"name": "test1", "command": ["python", "-c", "print('Hello')"]},
            {
                "name": "test2",
                "command": ["python", "-c", "import time; time.sleep(1)"],
            },
            {
                "name": "test3",
                "command": ["python", "-c", "import time; time.sleep(10)"],
            },
        ]

        results = await orchestrator_async.run_tests_in_parallel(
            tests, timeout=3, max_workers=2
        )
        assert results["test1"]["status"] == "passed"
        assert results["test1"]["output"] == "Hello"
        assert results["test2"]["status"] == "passed"
        assert results["test3"]["status"] == "timeout"

    asyncio.run(_run())
