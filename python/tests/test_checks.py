import copy
import hashlib
import json
import zipfile

import pytest

import osa

from conftest import CONFORMANCE, EXAMPLES, load

DOCUMENT = load(EXAMPLES / "three-sources.osa.json")


@pytest.mark.parametrize(
    "value",
    [
        "2026",
        "2026-03",
        "2026-03-14",
        "2026-03-14~",
        "2026-03?",
        "2026-03-14%",
        "2026-03-14/2026-03-16",
        "../2026-03-14",
        "2026-03-14/..",
        "2026-03-14~/2026-03-16?",
        "2026-03-14T08:30:00Z",
        "2026-03-14T08:30:00.250+02:00",
        "2026-03-14T08:30:00Z/2026-03-14T09:00:00Z",
        "../2026-03-14T08:30:00Z",
        "2026-03-14T08:30:00Z/..",
    ],
)
def test_time_value_passes(value):
    assert osa.is_time_value(value)


@pytest.mark.parametrize(
    "value",
    [
        "",
        "26",
        "2026-3-14",
        "2026-02-30",
        "2026-13",
        "14/03/2026",
        "2026-03-14T08:30:00",
        "2026-03-14T08:30Z",
        "2026-03-14 08:30:00Z",
        "2026-03-14~?",
        "2026-03-14?~",
        "2026-03-14T08:30:00Z~",
        "2026-03-14T08:30:00Z%",
        "2026-03-14/2026-03-14T09:00:00Z",
        "2026-03-14T08:30:00Z/2026-03-16",
        "2026-03-14T08:30:00Z~/2026-03-14T09:00:00Z",
        "../..",
        "2026/2027/2028",
        "/2026",
    ],
)
def test_time_value_fails(value):
    assert not osa.is_time_value(value)


def media_document(contents: dict[str, bytes]):
    document = copy.deepcopy(DOCUMENT)
    digests = {key: hashlib.sha256(data).hexdigest() for key, data in contents.items()}
    document["sources"][0]["media"]["sha256"] = digests["video"]
    document["events"][0]["proof"]["media"][0]["sha256"] = digests["proof"]
    return document, digests


def write_package(path, document, entries: dict[str, bytes]):
    with zipfile.ZipFile(path, "w") as archive:
        if document is not None:
            archive.writestr(osa.PACKAGE_DOCUMENT, json.dumps(document))
        for name, data in entries.items():
            archive.writestr(name, data)
    return path


CONTENTS = {"video": b"video bytes", "proof": b"proof image bytes"}


def test_package_with_some_files_reads(tmp_path):
    document, digests = media_document(CONTENTS)
    package = write_package(tmp_path / "a.osa.zip", document, {f"files/{digests['video']}": CONTENTS["video"]})
    assert osa.read_package(package) == document


@pytest.mark.parametrize("extension", ["", ".mp4", ".tar.gz"])
def test_package_file_reads_with_or_without_an_extension(tmp_path, extension):
    document, digests = media_document(CONTENTS)
    package = write_package(tmp_path / "a.osa.zip", document, {f"files/{digests['video']}{extension}": CONTENTS["video"]})
    assert osa.read_package(package) == document


@pytest.mark.parametrize(
    ("entries", "code"),
    [
        (lambda d: {f"files/{d['video']}": b"other bytes"}, "osa_package_digest"),
        (lambda d: {f"files/{hashlib.sha256(b'x').hexdigest()}": b"x"}, "osa_package_unnamed"),
        (lambda d: {"notes.txt": b"x"}, "osa_package_unnamed"),
        (lambda d: {f"files/{d['video']}.mp4": b"other bytes"}, "osa_package_digest"),
        (lambda d: {f"files/{hashlib.sha256(b'x').hexdigest()}.mp4": b"x"}, "osa_package_unnamed"),
        (lambda d: {f"files/{d['video'][:60]}.mp4": CONTENTS["video"]}, "osa_package_unnamed"),
        (lambda d: {f"files/{d['video']}": CONTENTS["video"], f"files/{d['video']}.mp4": CONTENTS["video"]}, "osa_package_duplicate"),
    ],
)
def test_package_with_a_wrong_file_fails(tmp_path, entries, code):
    document, digests = media_document(CONTENTS)
    package = write_package(tmp_path / "a.osa.zip", document, entries(digests))
    with pytest.raises(osa.ValidationError) as error:
        osa.read_package(package)
    assert error.value.validator == code


def test_package_without_document_fails(tmp_path):
    with pytest.raises(osa.ValidationError) as error:
        osa.read_package(write_package(tmp_path / "a.osa.zip", None, {}))
    assert error.value.validator == "osa_package_document"


def test_package_with_an_invalid_document_fails(tmp_path):
    document = load(CONFORMANCE / "source-not-cited.osa.json")
    with pytest.raises(osa.ValidationError) as error:
        osa.read_package(write_package(tmp_path / "a.osa.zip", document, {}))
    assert error.value.validator == "osa_uncited_source"


def test_case_allows_zero_events_and_uncited_sources():
    document = load(EXAMPLES / "case-in-progress.osa.json")
    osa.validate(document)
    empty = copy.deepcopy(document)
    empty["sources"] = []
    osa.validate(empty)


def test_case_still_checks_other_rules():
    document = load(EXAMPLES / "case.osa.json")
    broken_ref = copy.deepcopy(document)
    broken_ref["events"][0]["sources"][0]["id"] = "11111111-1111-4111-8111-111111111111"
    codes = {error.validator for error in osa.iter_errors(broken_ref)}
    assert "osa_unknown_source" in codes

    dup_source = copy.deepcopy(document)
    dup_source["sources"].append(copy.deepcopy(dup_source["sources"][0]))
    codes = {error.validator for error in osa.iter_errors(dup_source)}
    assert codes == {"osa_duplicate_source"}

    dup_event = copy.deepcopy(document)
    dup_event["events"].append(copy.deepcopy(dup_event["events"][0]))
    codes = {error.validator for error in osa.iter_errors(dup_event)}
    assert codes == {"osa_duplicate_event"}

    bad_source = copy.deepcopy(document)
    del bad_source["sources"][1]["links"]
    codes = {error.validator for error in osa.iter_errors(bad_source)}
    assert codes == {"osa_source_without_content"}


def test_standalone_document_refuses_empty_events_and_uncited_sources():
    document = load(EXAMPLES / "case-in-progress.osa.json")
    del document["case"]
    codes = {error.validator for error in osa.iter_errors(document)}
    assert codes == {"minItems", "osa_uncited_source"}

    no_sources = copy.deepcopy(DOCUMENT)
    no_sources["sources"] = []
    codes = {error.validator for error in osa.iter_errors(no_sources)}
    assert codes == {"minItems", "osa_unknown_source"}


def test_package_with_case_and_uncited_source_media_reads(tmp_path):
    document = load(EXAMPLES / "case-in-progress.osa.json")
    media_bytes = b"collected clip bytes"
    digest = hashlib.sha256(media_bytes).hexdigest()
    document["sources"][0]["media"] = {"sha256": digest, "mime": "video/mp4"}
    package = write_package(tmp_path / "case.osa.zip", document, {f"files/{digest}.mp4": media_bytes})
    assert osa.read_package(package) == document

    bad_package = write_package(tmp_path / "case-bad.osa.zip", document, {f"files/{digest}.mp4": b"corrupted"})
    with pytest.raises(osa.ValidationError) as error:
        osa.read_package(bad_package)
    assert error.value.validator == "osa_package_digest"
