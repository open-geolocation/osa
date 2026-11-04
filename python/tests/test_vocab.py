import json

import pytest

from conftest import REPO, load
from osa import vocab

VOCAB = REPO / "vocab"
DEFS = load(REPO / "schemas" / "defs" / "vocab.schema.json")["$defs"]
FILES = sorted(p for p in VOCAB.glob("*.json"))


def test_every_vocabulary_has_a_schema_enum():
    assert {p.stem.replace("-", "_") for p in FILES} == set(DEFS)


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_vocabulary_matches_schema_enum(path):
    vocabulary = load(path)
    assert vocabulary["id"] == path.stem
    assert vocabulary["label"] and vocabulary["definition"]
    ids = [term["id"] for term in vocabulary["terms"]]
    assert len(ids) == len(set(ids))
    for term in vocabulary["terms"]:
        assert set(term) == {"id", "label", "definition"}
        assert term["label"] and term["definition"]
    assert ids == DEFS[path.stem.replace("-", "_")]["enum"]


def test_context_names_every_vocabulary():
    context = json.loads((VOCAB / "context.jsonld").read_text(encoding="utf-8"))["@context"]
    for path in FILES:
        assert path.stem in json.dumps(context), path.stem


def test_names_lists_every_vocabulary_file():
    assert vocab.names() == [p.stem for p in FILES]


@pytest.mark.parametrize("name", vocab.names())
def test_package_vocabulary_equals_schema_enum(name):
    assert vocab.load(name)["id"] == name
    assert vocab.terms(name) == tuple(DEFS[name.replace("-", "_")]["enum"])


def test_unknown_vocabulary_raises_key_error():
    for read in (vocab.terms, vocab.load):
        with pytest.raises(KeyError):
            read("no-such-vocabulary")
