# PNG Metadata Reader

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Stdlib Only](https://img.shields.io/badge/Dependencies-None%20(stdlib%20only)-orange)

Read PNG metadata — dimensions, bit depth, colour type, and every chunk (IHDR, tEXt, gAMA, pHYs, ...) — with stdlib only.

## Features

- 100% Python standard library — no PIL, no external dependencies
- Works with real image files (PPM/PNG/BMP as applicable)
- Simple command-line interface with `--help`
- Built-in `--demo` mode that generates a sample image, so you can try it with no files

## How to Run

```bash
python3 png_metadata_reader.py --demo
```

Or on your own image:

```bash
python3 png_metadata_reader.py image.png
```

See all options with:

```bash
python3 png_metadata_reader.py --help
```

## Example Output

```
PNG: image.png
  Dimensions : 16x16
  Bit depth  : 8
  Colour type: Truecolour (RGB)
  Chunks (4):
    IHDR      13 bytes
    tEXt      32 bytes - Software = png_metadata_reader demo
```

## Author

**Shabd Vyas** — Junior AI Engineer | [github.com/shabdvyas](https://github.com/shabdvyas)
