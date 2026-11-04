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
