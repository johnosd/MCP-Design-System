"""Run every discovered critical test and close only this run's child workers."""
import gc
import json
import multiprocessing
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests')]


class TimedResult(unittest.TextTestResult):
    def startTestRun(self):
        self.durations = []
        super().startTestRun()

    def startTest(self, test):
        self.case_started = time.perf_counter()
        super().startTest(test)

    def stopTest(self, test):
        self.durations.append({'id': test.id(), 'seconds': round(time.perf_counter() - self.case_started, 3)})
        super().stopTest(test)


def close_workers():
    gc.collect()
    children = multiprocessing.active_children()
    deadline = time.monotonic() + 1
    for child in children:
        child.join(timeout=max(0, deadline - time.monotonic()))
    terminated = []
    for child in children:
        if child.is_alive():
            child.terminate()
            terminated.append(child.pid)
    for child in children:
        child.join(timeout=3)
    return terminated, [child.pid for child in children if child.is_alive()]


def main():
    suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'))
    started = time.perf_counter()
    result = unittest.TextTestRunner(verbosity=2, resultclass=TimedResult).run(suite)
    test_seconds = time.perf_counter() - started
    terminated, remaining = close_workers()
    report = {
        'status': 'passed' if result.wasSuccessful() and not remaining else 'failed',
        'count': result.testsRun, 'skipped': len(result.skipped),
        'failures': len(result.failures), 'errors': len(result.errors),
        'test_seconds': round(test_seconds, 3),
        'elapsed_seconds': round(time.perf_counter() - started, 3),
        'workers_closed': len(terminated), 'workers_remaining': remaining,
        'slowest': sorted(result.durations, key=lambda row: row['seconds'], reverse=True)[:20],
    }
    destination = ROOT / '.cache/tests/critical-last.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(f"Critical suite: {report['count']} tests; {report['elapsed_seconds']:.3f}s including cleanup.", flush=True)
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
