# Check a Markdown chapter list before building an EPUB

If a chapter drops out of your outline, Pandoc can still produce a perfectly readable book. This small Python script compares a dedicated chapter folder against a master note written with Obsidian embeds. It gives Pandoc the **listed order**, even when filenames sort differently.

It catches skipped, repeated, empty and missing files. It reports errors to stderr and returns 1 without printing a partial list. No network calls, package installs or vault plugin. Run it on a copy of a single manuscript.

## Try the two-chapter example

Use Python 3.9+ in a UTF-8 terminal. From the extracted repository run

```sh
cd example
python3 -B ../note_order.py
```

Expected output

```yaml
input-files: ["chapters/Prepare.md", "chapters/Build.md"]
```

Delete the second line of the example Order.md. Run the command again. You should see `Unlisted chapter: 'Build'`. Restore the line. With Pandoc installed you can now build the book from the same directory. These commands create or replace order.yaml and example.epub. Run them only in the example folder.

```sh
python3 -B ../note_order.py > order.yaml &&
  pandoc -d order.yaml --metadata title='Two steps' --toc -o example.epub
```

Open the contents page. **Prepare** should precede **Build**. Tested with Pandoc 3.8.2.1. The checker only reads files. The shell and Pandoc create the outputs.

## Use it with your own writing

1. Put only publishable chapter copies in a flat `chapters/` directory. Keep drafts and private notes elsewhere. Review the chapter contents before publishing.
2. Beside that directory, make a plain UTF-8 `Order.md`. Use one whole-note embed per line, like `![[chapters/Getting started]]` for `chapters/Getting started.md`. Blank lines are fine. Use exact spelling and case.
3. Run the script from the directory containing Order.md. Save the resulting defaults file outside chapters. Run Pandoc from that same working directory. Use fresh output names and check the result.

Names start with a letter, number or underscore and can also contain spaces, periods and hyphens. No aliases, headings in the outline, section embeds, symlinks or subfolders. Files without a Markdown extension are ignored. This checks membership and emits order. It cannot guess the intended order, resolve links inside chapter text, convert Obsidian syntax or judge layout. An intentional placeholder in a lecture note does not count as a missing chapter.

To run the checks from the repository root use `python3 -B -m unittest test_order`.

## After export

The script is free to run locally on personal and commercial books. No purchase or account required. Built with AI assistance by Proofwork.

If you need to check the exported navigation, our optional [single EPUB 3 check](https://proofwork-desk.pages.dev/epub/?ref=demo) runs in the browser and counts actions by source. The page also links to Chapter Drift, our separate offline comparison of two versions (US$5 minimum). Neither tool is needed to assemble your manuscript.
