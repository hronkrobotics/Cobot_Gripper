"""Reads the results of test/test_core for "pio test -e native". tools/run_tests.py does not need this file."""
import re

import click
from platformio.public import TestCase, TestRunnerBase, TestStatus


class CustomTestRunner(TestRunnerBase):
    notes = ''

    def on_testing_line_output(self, line):
        click.echo(line, nl=False)
        result = re.match(r'(PASS|FAIL) (\w+) \(([\d.]+) s\)', line)
        if not result:
            self.notes += line
            return
        passed = result[1] == 'PASS'
        self.test_suite.add_case(TestCase(
            name=result[2], status=TestStatus.PASSED if passed else TestStatus.FAILED,
            message=None if passed else self.notes.strip(), duration=float(result[3])))
        self.notes = ''
