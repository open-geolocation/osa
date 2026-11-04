from pathlib import Path

import pytest

import osa
from osa.models import Document

from conftest import EXAMPLES, load


def examples(folder: str) -> list[Path]:
    return sorted((EXAMPLES / folder).glob("*.json"))


CORE_ONLY = examples("valid/core")
PUBLISHABLE = examples("valid/publishable")
VALID = CORE_ONLY + PUBLISHABLE
CORE_INVALID = examples("invalid/core")
FLOOR_INVALID = examples("invalid/publishable")
BRANCH = {"event": 0, "source": 1, "request": 2}


def stem(path: Path) -> str:
    return f"{path.parent.name}/{path.stem}"


def broken_paths(document, profile: str) -> set[str]:
    """Where the document breaks a rule, read inside the branch its item type selects."""
    paths = set()
    for error in osa.iter_errors(document, profile):
        errors = [error]
        if error.validator == "oneOf":
            branch = BRANCH[error.instance["type"]]
            errors = [one for one in error.context if one.relative_schema_path[0] == branch]
        paths.update("/".join(map(str, one.absolute_path)) for one in errors)
    return paths


def test_fixtures_exist():
    assert CORE_ONLY and PUBLISHABLE and CORE_INVALID and FLOOR_INVALID


@pytest.mark.parametrize("path", VALID, ids=stem)
def test_valid_example_meets_core(path: Path):
    osa.validate(load(path))


@pytest.mark.parametrize("path", VALID, ids=stem)
def test_valid_example_loads_into_models(path: Path):
    assert Document.model_validate(load(path)).items


@pytest.mark.parametrize("path", PUBLISHABLE, ids=stem)
def test_publishable_example_meets_publishable(path: Path):
    osa.validate(load(path), profile="publishable")


@pytest.mark.parametrize("path", CORE_ONLY, ids=stem)
def test_core_only_example_misses_the_floor(path: Path):
    with pytest.raises(osa.ValidationError):
        osa.validate(load(path), profile="publishable")


@pytest.mark.parametrize("path", CORE_INVALID, ids=stem)
@pytest.mark.parametrize("profile", osa.PROFILES)
def test_core_invalid_example_fails_every_profile(path: Path, profile: str):
    with pytest.raises(osa.ValidationError):
        osa.validate(load(path), profile=profile)


@pytest.mark.parametrize("path", CORE_INVALID, ids=stem)
def test_core_invalid_example_breaks_one_rule(path: Path):
    assert len(broken_paths(load(path), "core")) == 1


@pytest.mark.parametrize("path", FLOOR_INVALID, ids=stem)
def test_floor_invalid_example_meets_core(path: Path):
    osa.validate(load(path))


@pytest.mark.parametrize("path", FLOOR_INVALID, ids=stem)
def test_floor_invalid_example_breaks_one_floor_rule(path: Path):
    document = load(path)
    with pytest.raises(osa.ValidationError):
        osa.validate(document, profile="publishable")
    assert len(broken_paths(document, "publishable")) == 1


def test_unknown_profile_is_refused():
    with pytest.raises(ValueError):
        osa.validate(load(PUBLISHABLE[0]), profile="strict")
