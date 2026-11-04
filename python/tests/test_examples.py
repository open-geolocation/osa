from pathlib import Path

import pytest

import osa
from osa.models import Document

from conftest import EXAMPLES, load

VALID = sorted((EXAMPLES / "valid").glob("*.json"))
INVALID = sorted((EXAMPLES / "invalid").glob("*.json"))
BRANCH = {"event": 0, "source": 1, "request": 2}


def broken_paths(document) -> set[str]:
    """Where the document breaks a rule, read inside the branch its item type selects."""
    paths = set()
    for error in osa.iter_errors(document):
        errors = [error]
        if error.validator == "oneOf":
            branch = BRANCH[error.instance["type"]]
            errors = [one for one in error.context if one.relative_schema_path[0] == branch]
        paths.update("/".join(map(str, one.absolute_path)) for one in errors)
    return paths


def test_fixtures_exist():
    assert VALID and INVALID


@pytest.mark.parametrize("path", VALID, ids=lambda p: p.stem)
def test_valid_example_passes(path: Path):
    osa.validate(load(path))


@pytest.mark.parametrize("path", VALID, ids=lambda p: p.stem)
def test_valid_example_loads_into_models(path: Path):
    assert Document.model_validate(load(path)).items


@pytest.mark.parametrize("path", INVALID, ids=lambda p: p.stem)
def test_invalid_example_fails(path: Path):
    with pytest.raises(osa.ValidationError):
        osa.validate(load(path))


@pytest.mark.parametrize("path", INVALID, ids=lambda p: p.stem)
def test_invalid_example_breaks_one_rule(path: Path):
    assert len(broken_paths(load(path))) == 1
