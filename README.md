# Markdown Link Extractor

Extract single-line inline Markdown links and images into JSON with one-based source line numbers. The source is read as UTF-8 and never modified. Reference-style links, nested bracket labels, and links spanning lines are outside the current scope.

```powershell
python markdown_link_extractor.py README.md
```

Requires Python 3.10+; standard library only. Run tests with `python -m unittest discover -s tests -v`.
