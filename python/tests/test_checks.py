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
    document = load(CONFORMANCE / "empty-document.osa.json")
    with pytest.raises(osa.ValidationError) as error:
        osa.read_package(write_package(tmp_path / "a.osa.zip", document, {}))
    assert error.value.validator == "osa_empty_document"


def test_cases_allow_zero_events_and_unreferenced_sources():
    document = load(EXAMPLES / "case-in-progress.osa.json")
    osa.validate(document)

    empty = copy.deepcopy(document)
    del empty["cases"][0]["sources"]
    empty["sources"] = []
    osa.validate(empty)

    unreferenced = copy.deepcopy(document)
    del unreferenced["cases"][0]["sources"]
    osa.validate(unreferenced)


def test_multiple_cases_can_share_an_event_and_use_ref_extensions():
    document = load(EXAMPLES / "case.osa.json")
    assert len(document["cases"]) == 2
    assert document["cases"][0]["events"][0]["id"] == document["cases"][1]["events"][0]["id"]
    assert document["cases"][0]["events"][0]["azimut:folder"] == "verified"
    osa.validate(document)


def test_cases_still_check_other_rules():
    document = load(EXAMPLES / "case.osa.json")

    dup_case = copy.deepcopy(document)
    dup_case["cases"].append(copy.deepcopy(dup_case["cases"][0]))
    errors = list(osa.iter_errors(dup_case))
    assert {error.validator for error in errors} == {"osa_duplicate_case"}
    assert [list(error.path) for error in errors] == [["cases", 0, "id"], ["cases", 2, "id"]]

    unknown_case_event = copy.deepcopy(document)
    unknown_case_event["cases"][0]["events"][0]["id"] = "11111111-1111-4111-8111-111111111111"
    errors = list(osa.iter_errors(unknown_case_event))
    assert {error.validator for error in errors} == {"osa_unknown_event"}
    assert list(errors[0].path) == ["cases", 0, "events", 0, "id"]

    unknown_case_source = copy.deepcopy(document)
    unknown_case_source["cases"][0]["sources"][0]["id"] = "11111111-1111-4111-8111-111111111111"
    codes = {error.validator for error in osa.iter_errors(unknown_case_source)}
    assert codes == {"osa_unknown_source"}

    empty_case_events = copy.deepcopy(document)
    empty_case_events["cases"][0]["events"] = []
    codes = {error.validator for error in osa.iter_errors(empty_case_events)}
    assert codes == {"minItems"}

    bad_ref_key = copy.deepcopy(document)
    bad_ref_key["cases"][0]["events"][0]["folder"] = "verified"
    codes = {error.validator for error in osa.iter_errors(bad_ref_key)}
    assert codes == {"additionalProperties"}

    broken_ref = copy.deepcopy(document)
    broken_ref["events"][0]["sources"][0]["id"] = "11111111-1111-4111-8111-111111111111"
    codes = {error.validator for error in osa.iter_errors(broken_ref)}
    assert codes == {"osa_unknown_source"}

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


def test_standalone_sources_validate_without_cases_or_events():
    document = load(EXAMPLES / "standalone-source.osa.json")
    osa.validate(document)

    stripped_case = load(EXAMPLES / "case-in-progress.osa.json")
    del stripped_case["cases"]
    osa.validate(stripped_case)

    with_extra_source = copy.deepcopy(DOCUMENT)
    with_extra_source["sources"].append(copy.deepcopy(document["sources"][0]))
    osa.validate(with_extra_source)


def test_empty_document_fails_and_event_refs_still_require_sources():
    empty = load(CONFORMANCE / "empty-document.osa.json")
    errors = list(osa.iter_errors(empty))
    assert {error.validator for error in errors} == {"osa_empty_document"}
    assert list(errors[0].path) == []

    no_sources = copy.deepcopy(DOCUMENT)
    no_sources["sources"] = []
    codes = {error.validator for error in osa.iter_errors(no_sources)}
    assert codes == {"osa_unknown_source"}


def test_package_with_standalone_source_media_reads(tmp_path):
    document = load(EXAMPLES / "standalone-source.osa.json")
    media_bytes = b"standalone clip bytes"
    digest = hashlib.sha256(media_bytes).hexdigest()
    document["sources"][0]["media"]["sha256"] = digest
    package = write_package(tmp_path / "standalone-source.osa.zip", document, {f"files/{digest}.mp4": media_bytes})
    assert osa.read_package(package) == document

    bad_package = write_package(tmp_path / "standalone-source-bad.osa.zip", document, {f"files/{digest}.mp4": b"corrupted"})
    with pytest.raises(osa.ValidationError) as error:
        osa.read_package(bad_package)
    assert error.value.validator == "osa_package_digest"


def test_package_with_cases_and_collected_source_media_reads(tmp_path):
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


def test_source_versions_are_cited_by_version():
    document = load(EXAMPLES / "source-versions.osa.json")
    osa.validate(document)
    assert [source["version"] for source in document["sources"]] == [1, 2]
    assert [event["sources"][0]["version"] for event in document["events"]] == [1, 2]


def test_a_citation_without_version_reads_the_only_entry():
    document = load(EXAMPLES / "source-versions.osa.json")
    document["sources"].pop()
    document["events"].pop()
    del document["events"][0]["sources"][0]["version"]
    osa.validate(document)

    unversioned = copy.deepcopy(document)
    del unversioned["sources"][0]["version"]
    osa.validate(unversioned)

    cites_version = copy.deepcopy(unversioned)
    cites_version["events"][0]["sources"][0]["version"] = 1
    codes = {error.validator for error in osa.iter_errors(cites_version)}
    assert codes == {"osa_unknown_source_version"}


def test_a_citation_without_version_reads_the_entry_without_version():
    document = load(EXAMPLES / "source-versions.osa.json")
    del document["sources"][0]["version"]
    del document["events"][0]["sources"][0]["version"]
    codes = {error.validator for error in osa.iter_errors(document)}
    assert codes == {"osa_source_without_version"}

    document["sources"][0]["version"] = 1
    document["events"][0]["sources"][0]["version"] = 1
    osa.validate(document)


def test_a_source_in_two_versions_keeps_the_other_source_rules():
    document = load(EXAMPLES / "source-versions.osa.json")
    del document["sources"][1]["media"]
    codes = {error.validator for error in osa.iter_errors(document)}
    assert codes == set()

    del document["sources"][1]["links"]
    codes = {error.validator for error in osa.iter_errors(document)}
    assert codes == {"osa_source_without_content"}

    unknown = load(EXAMPLES / "source-versions.osa.json")
    unknown["events"][0]["sources"][0]["id"] = "11111111-1111-4111-8111-111111111111"
    codes = {error.validator for error in osa.iter_errors(unknown)}
    assert codes == {"osa_unknown_source"}
