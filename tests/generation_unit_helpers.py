"""Isolate visual stages in API, publication and limit unit tests only.

Use only for unrelated visual preconditions in boundary tests. Inspection,
refinement validation, runtime assertions and the locked contracts remain real.
"""
from contextlib import contextmanager
from unittest.mock import patch


@contextmanager
def isolated_catalog_measurements():
    with patch('website_downloader.design_system.fidelity.verify'), patch(
        'website_downloader.design_system.quality.check',
        return_value={'passes': 0, 'fixed': [], 'pending': [], 'viewports': []},
    ):
        yield


def isolate_catalog_measurements(test):
    for target, value in (
        ('website_downloader.design_system.fidelity.verify', None),
        ('website_downloader.design_system.quality.check',
         {'passes': 0, 'fixed': [], 'pending': [], 'viewports': []}),
    ):
        patcher = patch(target, return_value=value)
        patcher.start()
        test.addCleanup(patcher.stop)
