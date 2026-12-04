import pytest

import osa

from conftest import EXAMPLES, REPO, load

VECTORS = [
    ("example", "event", "1234", "14bb0d97-9cd2-5d38-9cd5-eeeaa59e1d21"),
    ("example", "source", "1234", "1ccc6336-0e76-5700-9cde-ae7ddb661d90"),
    ("example", "case", "1234", "33a41bde-894a-5838-8786-ade6fa05bfc8"),
    ("example", "event", "EV-0042", "0365a22e-f29b-506a-bc33-4d6b3d7104cf"),
    ("example", "event", "ev-0042", "bf465272-b23c-5061-9274-b6a5abcc4814"),
    ("example", "event", "a3f1c2d4-5b6e-4f70-1c2d-3e4f5a6b7c8d", "1f433860-2927-582f-8e75-c8fcab2bff89"),
    ("example", "event", "layer:42", "bdc931c2-2a37-5d54-b95f-da70abcf4a27"),
    ("example", "event", "точка-7", "b4a35c8c-1734-5788-95e1-da2fd2a492e4"),
    ("example", "event", "4F1C0C2E-8A7B-4D2E-9C1A-2B3C4D5E6F70", "4f1c0c2e-8a7b-4d2e-9c1a-2b3c4d5e6f70"),
]


def test_namespace_is_fixed():
    assert str(osa.OSA_IDS) == "1d13e93c-12c1-5109-b2bf-0123761aa18f"


@pytest.mark.parametrize(("producer", "kind", "native_id", "expected"), VECTORS)
def test_derive_id_gives_the_vector(producer, kind, native_id, expected):
    assert osa.derive_id(producer, kind, native_id) == expected


@pytest.mark.parametrize(("producer", "kind", "native_id", "expected"), VECTORS)
def test_vector_is_in_the_specification(producer, kind, native_id, expected):
    rows = (REPO / "docs" / "format.md").read_text(encoding="utf-8").splitlines()
    cells = [f"`{producer}`", f"`{kind}`", f"`{native_id}`", f"`{expected}`"]
    assert any(all(cell in row for cell in cells) for row in rows)


@pytest.mark.parametrize(("producer", "kind", "native_id", "expected"), VECTORS)
def test_derived_id_is_a_valid_id(producer, kind, native_id, expected):
    document = load(EXAMPLES / "three-sources.osa.json")
    document["events"][0]["id"] = osa.derive_id(producer, kind, native_id)
    osa.validate(document)


def test_native_id_is_used_as_published():
    ids = {osa.derive_id("example", "event", native_id) for native_id in ["1234", " 1234", "1234 ", "01234"]}
    assert len(ids) == 4


def test_producer_and_kind_separate_records():
    ids = {osa.derive_id(producer, kind, "1234") for producer in ["example", "example_b"] for kind in ["case", "event", "source"]}
    assert len(ids) == 6


@pytest.mark.parametrize(
    "producer",
    ["example", "example_2", "a" * 64, "a" * 65, "Example", "2example", "_example", "example-db", "example:", "exa mple", ""],
)
def test_producer_follows_the_tool_grammar(producer):
    document = load(EXAMPLES / "three-sources.osa.json")
    document["producer"]["tool"] = producer
    valid = not list(osa.iter_errors(document))
    if valid:
        osa.derive_id(producer, "event", "1234")
    else:
        with pytest.raises(ValueError):
            osa.derive_id(producer, "event", "1234")


@pytest.mark.parametrize(
    ("producer", "kind", "native_id"),
    [
        ("example\n", "event", "1234"),
        (None, "event", "1234"),
        ("example", "Event", "1234"),
        ("example", "events", "1234"),
        ("example", "proof", "1234"),
        ("example", "event", ""),
        ("example", "event", 1234),
        ("example", "event", None),
    ],
)
def test_derive_id_refuses_a_wrong_argument(producer, kind, native_id):
    with pytest.raises(ValueError):
        osa.derive_id(producer, kind, native_id)
