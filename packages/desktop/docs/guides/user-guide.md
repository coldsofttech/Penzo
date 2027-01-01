# Writing the in-app user guide

**Settings > Help** merges the Markdown topics of the desktop app and of each licensed add-on.

## Where the files are

| Owner | Folder |
|---|---|
| Free topics | `packages/desktop/src/penzo_desktop/_guides/` |
| An add-on's topics | `_guides/` inside its package |

Core holds no content. The desktop app names its folder with `penzo.addons.set_guides_folder`.

## A topic

One `.md` file per topic, starting with a header:

```markdown
---
id: accounts
title: Accounts
section: Money
order: 10
---
Text of the topic.
```

An add-on can add text to a topic instead, with `extends: accounts` as the whole header. It
cannot replace a topic: the first `id` wins, and the app's own topics are read first.

## What renders

`##` and `###` headings, paragraphs, `-` and `1.` lists, `>` notes, `**bold**`, `` `code` `` and
pictures. Links, tables and HTML show as plain text.

## Pictures

Put WebP files in `_guides/images/` and use `![What it shows](images/name.webp)`. Names are lower
case letters, digits, `-` and `_`. Keep each under 100 KB, use demo data only, and add one only
where words are not enough.

## An add-on's guide

Add a method that returns the folder, and include `_guides/**/*` in the package data:

```python
def guides(self) -> str:
    """Return the folder of this add-on's guide."""
    from pathlib import Path

    self.license.require()
    return str(Path(__file__).parent / "_guides")
```
