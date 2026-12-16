# Unify Slicer 0.9.0 Beta - Features (PDF)

The features PDF is rebuilt from two scripts: `figs.py` draws the diagrams (*.png) and `mk.py` builds the PDF (ReportLab).
They are packed in `features_src.tar.xz.b85` (tar.xz, base85, 100-char lines). Current as of the Dec 16, 2026 build (214a80a).

Unpack and build:

```
python3 -c "import base64;open('src.tar.xz','wb').write(base64.b85decode(open('features_src.tar.xz.b85').read().replace('\n','')))"
tar xJf src.tar.xz && python3 figs.py && python3 mk.py
```

Output: `Unify Slicer 0.9.0 Beta - Features.pdf` in the same folder.

Rules: every feature in Unify gets a section with pictures; the PDF lists only what is currently in Unify.
