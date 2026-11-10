from pathlib import Path

import pytest

import osa
from osa.models import Document

from conftest import CONFORMANCE, EXAMPLES, load

VALID = sorted(EXAMPLES.glob("*.osa.json"))
INVALID = sorted(CONFORMANCE.glob("*.osa.json"))

EXPECTED = {
    "camera-point-without-source": "osa_camera_without_source",
    "event-cites-unknown-source": "osa_unknown_source",
    "event-id-twice": "osa_duplicate_event",
    "observed-time-without-source": "osa_observed_without_source",
    "optional-field-set-to-null": "type",
    "point-names-unknown-source": "osa_unknown_source",
    "source-listed-twice": "osa_duplicate_source",
    "source-not-cited": "osa_uncited_source",
    "source-without-links-or-media": "osa_source_without_content",
    "time-instant-with-suffix": "osa_time_value",
    "time-instant-without-offset": "osa_time_value",
    "time-interval-mixed": "osa_time_value",
    "time-names-unknown-source": "osa_unknown_source",
    "unknown-key-without-prefix": "additionalProperties",
}


def name(path: Path) -> str:
    return path.name.removesuffix(".osa.json")


def test_every_invalid_example_has_an_expected_code():
    assert VALID
    assert sorted(map(name, INVALID)) == sorted(EXPECTED)


@pytest.mark.parametrize("path", VALID, ids=name)
def test_valid_example_validates(path: Path):
    osa.validate(load(path))


@pytest.mark.parametrize("path", VALID, ids=name)
def test_valid_example_loads_into_models(path: Path):
    assert Document.model_validate(load(path)).events


@pytest.mark.parametrize("path", INVALID, ids=name)
def test_invalid_example_fails_with_its_code(path: Path):
    codes = {error.validator for error in osa.iter_errors(load(path))}
    assert codes == {EXPECTED[name(path)]}
    with pytest.raises(osa.ValidationError):
        osa.validate(load(path))
