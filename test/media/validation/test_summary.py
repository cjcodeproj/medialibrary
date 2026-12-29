'''Tests for the optional per-test report from the media validator.'''

from contextlib import redirect_stdout
from io import StringIO
import runpy
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from media.validation.core.status import StatusCode, TestResult, Tray
from media.validation.core.validator import Validator


def run_validator(results, *options):
    '''Run the report on known results without loading an XML repository.'''
    args = ['validate', '--mediapath', '.', '--no-list', *options]
    loader = SimpleNamespace(load_media_dev=lambda path: [])
    with patch('sys.argv', args), \
            patch.dict('sys.modules', {'media.tools.common': loader}), \
            patch.object(Validator, 'run_tests', return_value=results), \
            redirect_stdout(StringIO()) as output:
        runpy.run_module('media.tools.media.validate', run_name='__main__')
    return output.getvalue()


class TestValidationSummary(unittest.TestCase):
    '''Check the summary across media and individual content items.'''

    def test_summary_is_optional(self):
        '''No report is emitted by default with the list disabled.'''
        self.assertEqual(run_validator([]), '')

    def test_summary_counts_runs(self):
        '''Include all runs, even when only failed media are listed.'''
        first = Tray(SimpleNamespace(contents=[None, None]), 4)
        second = Tray(SimpleNamespace(contents=[None]), 4)
        for item in (first, second):
            title = TestResult('media.title', 5)
            title.autopass()
            item.status.add_result(title)

        name = 'movie.technical.runtime.value'
        passed = TestResult(name, 5)
        passed.autopass()
        first.status.contents[0].add_result(passed)
        skipped = TestResult(name, 5)
        skipped.skip()
        first.status.contents[1].add_result(skipped)
        failed = TestResult(name, 5)
        failed.result(3, StatusCode.FAIL)
        second.status.contents[0].add_result(failed)
        first.status.calculate()
        second.status.calculate()

        output = run_validator([first, second], '--filter', 'failed',
                               '--stats', '--test-summary')
        self.assertIn('Sample Set', output)
        self.assertEqual([line.split() for line in output.splitlines()[-3:]],
                         [['Test', 'Passed/Run'], ['media.title', '2/2'],
                          [name, '1/2']])

    def test_skipped_only(self):
        '''A skipped test contributes neither a pass nor a run.'''
        item = Tray(SimpleNamespace(contents=[]), 4)
        skipped = TestResult('media.title', 5)
        skipped.skip()
        item.status.add_result(skipped)
        self.assertEqual(run_validator([item], '--test-summary').strip(),
                         'No tests run.')
