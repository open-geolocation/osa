import copy

import pytest

import osa

from conftest import EXAMPLES, load

DOCUMENT = load(EXAMPLES / "valid" / "publishable" / "from-vidit-event.json")
PROOF_IMAGE = DOCUMENT["items"][0]["proof"]["media"][0]["sha256"]
OTHER = "f" * 64


def with_proof_text(text: str):
    document = copy.deepcopy(DOCUMENT)
    document["items"][0]["proof"]["text"] = text
    return document


def check_names(document, profile: str = "core") -> list[str]:
    return [error.validator for error in osa.iter_errors(document, profile)]


@pytest.mark.parametrize("profile", osa.PROFILES)
def test_referenced_proof_image_passes(profile: str):
    osa.validate(with_proof_text(f"Match.\n\n![Roofline](osa:media/{PROOF_IMAGE})"), profile=profile)


@pytest.mark.parametrize("profile", osa.PROFILES)
def test_unheld_proof_image_fails(profile: str):
    document = with_proof_text(f"![Roofline](osa:media/{PROOF_IMAGE}) ![Other](osa:media/{OTHER})")
    assert check_names(document, profile) == ["osa_proof_media"]
    with pytest.raises(osa.ValidationError, match=OTHER):
        osa.validate(document, profile=profile)


def test_malformed_media_reference_fails():
    assert check_names(with_proof_text("![Roofline](osa:media/abc123)")) == ["osa_proof_media"]


def test_proof_image_without_proof_media_fails():
    document = with_proof_text(f"![Roofline](osa:media/{PROOF_IMAGE})")
    del document["items"][0]["proof"]["media"]
    assert check_names(document) == ["osa_proof_media"]


def test_link_to_media_is_not_an_image():
    osa.validate(with_proof_text(f"See [the match](osa:media/{OTHER})."))


AZIMUT = load(EXAMPLES / "valid" / "publishable" / "from-azimut-proof.json")


def square(lng: float, lat: float) -> list[list[float]]:
    return [[lng, lat], [lng + 0.001, lat], [lng + 0.001, lat + 0.001], [lng, lat + 0.001], [lng, lat]]


def with_footprint(footprint, where: str = "location"):
    document = copy.deepcopy(AZIMUT)
    event = document["items"][0]
    target = event["location"] if where == "location" else event["sources"][0]["capture_position"]
    target["footprint"] = footprint
    return document


def squares(count: int):
    return {"type": "MultiPolygon", "coordinates": [[square(35 + index * 0.001, 47.8)] for index in range(count)]}


def test_footprint_at_the_position_cap_passes():
    osa.validate(with_footprint(squares(819)))


def test_footprint_over_the_position_cap_fails():
    assert check_names(with_footprint(squares(820))) == ["osa_footprint_size"]


def test_unclosed_hole_fails():
    hole = square(35.1626, 47.8389)[:-1] + [[35.1627, 47.8389]]
    footprint = {"type": "Polygon", "coordinates": [square(35.1624, 47.8388), hole]}
    errors = list(osa.iter_errors(with_footprint(footprint)))
    assert [error.validator for error in errors] == ["osa_ring_closed"]
    assert list(errors[0].absolute_path)[-2:] == ["coordinates", 1]


def test_capture_position_footprint_is_checked():
    footprint = {"type": "Polygon", "coordinates": [square(35.1619, 47.8387)[:-1] + [[35.162, 47.8387]]]}
    assert check_names(with_footprint(footprint, where="capture_position")) == ["osa_ring_closed"]


def test_extensions_are_not_checked():
    document = copy.deepcopy(AZIMUT)
    document["items"][0]["extensions"]["azimut"]["location"] = {"footprint": {"type": "Polygon", "coordinates": [[[0, 0], [1, 1]]]}}
    osa.validate(document)
