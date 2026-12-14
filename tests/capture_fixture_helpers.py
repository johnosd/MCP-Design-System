"""Build synthetic DS inputs sequentially; parallel capture has dedicated contracts."""
from contextlib import contextmanager
from dataclasses import replace
from unittest.mock import patch

import design_system_fixtures


@contextmanager
def sequential_fixture_capture():
    capture = design_system_fixtures.capture_site

    def sequential(options, **kwargs):
        return capture(replace(options, parallelism=1), **kwargs)

    with patch.object(design_system_fixtures, 'capture_site', side_effect=sequential):
        yield


def make_modern(*args, **kwargs):
    with sequential_fixture_capture():
        return design_system_fixtures.make_modern(*args, **kwargs)


def evidence_source(*args, **kwargs):
    from component_evidence_fixtures import evidence_source as build
    with sequential_fixture_capture():
        return build(*args, **kwargs)
