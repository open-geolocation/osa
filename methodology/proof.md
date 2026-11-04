# Proof

An event's `proof` holds the authors' reasoning and the images that show the match. `proof.text` is the reasoning, `proof.media` lists the images, and `proof.points` lists the other places the proof shows, as [Location and precision](location.md#proof-points) describes.

## Text

`proof.text` is Markdown in a restricted dialect:

- [CommonMark](https://spec.commonmark.org/), plus the strikethrough extension of [GitHub Flavored Markdown](https://github.github.com/gfm/): `~~text~~`.
- No raw HTML. A renderer shows any HTML in the text as literal text and never interprets it.
- No other extension: a table, a task list or a footnote renders as plain text.

The text is at most 200,000 characters.

## Images

Write a proof image as a Markdown image whose target is `osa:media/` followed by the image's SHA-256 digest:

```markdown
The roofline matches the drone frame at 0:07.

![Roofline against satellite imagery](osa:media/c0f6cc1bd17a291e074dc769691af44e8a9e28913b507306affc8c2a9a5b9fd5)
```

Every digest the text references appears in `proof.media`. A renderer resolves the reference to that media entry, and fetches the file from its `url`. An image in `proof.media` that the text does not reference still belongs to the proof, and a renderer shows it after the text.

JSON Schema cannot check that a referenced digest appears in `proof.media`. The `osa` Python package checks it under both profiles, and `osa.validate` fails with the check name `osa_proof_media` when a reference has no matching entry.
