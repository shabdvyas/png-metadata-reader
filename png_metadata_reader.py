#!/usr/bin/env python3
"""
png_metadata_reader.py - Read PNG file metadata (chunks) without PIL.

Parses the PNG signature and every chunk (IHDR, PLTE, tEXt, zTXt, iTXt,
tIME, gAMA, pHYs, IDAT, IEND, ...), reporting sizes, dimensions, colour
type, bit depth and any embedded text. Stdlib only (struct + zlib).

Usage:
    python3 png_metadata_reader.py image.png
    python3 png_metadata_reader.py --demo
"""
import argparse
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
COLOUR_TYPES = {0: "Grayscale", 2: "Truecolour (RGB)", 3: "Indexed-colour",
                4: "Grayscale + alpha", 6: "Truecolour + alpha (RGBA)"}


def parse_png(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != PNG_SIGNATURE:
        raise ValueError(f"Not a PNG file: {path}")
    chunks = []
    pos = 8
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("Truncated PNG chunk header")
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        cdata = data[pos + 8:pos + 8 + length]
        if len(cdata) < length:
            raise ValueError("Truncated PNG chunk data")
        chunks.append((ctype.decode("latin-1"), cdata))
        pos += 12 + length
        if ctype == b"IEND":
            break
    return chunks


def describe(chunks):
    info = {"chunks": []}
    for ctype, cdata in chunks:
        entry = {"type": ctype, "size": len(cdata)}
        if ctype == "IHDR":
            w, h, bit_depth, colour, comp, filt, interlace = struct.unpack(
                ">IIBBBBB", cdata)
            entry.update({"width": w, "height": h, "bit_depth": bit_depth,
                          "colour_type": COLOUR_TYPES.get(colour, f"Unknown ({colour})"),
                          "compression": comp, "filter": filt,
                          "interlace": "Adam7" if interlace else "None"})
            info["ihdr"] = entry
        elif ctype == "tEXt":
            key, _, value = cdata.partition(b"\x00")
            entry["text"] = f"{key.decode('latin-1', 'replace')} = " \
                            f"{value.decode('latin-1', 'replace')}"
        elif ctype == "tIME":
            y, mo, d, hh, mm, ss = struct.unpack(">HBBBBB", cdata)
            entry["text"] = f"{y:04d}-{mo:02d}-{d:02d} {hh:02d}:{mm:02d}:{ss:02d}"
        elif ctype == "gAMA":
            entry["text"] = f"gamma = {struct.unpack('>I', cdata)[0] / 100000:.5f}"
        elif ctype == "pHYs":
            px, py, unit = struct.unpack(">IIB", cdata)
            entry["text"] = f"{px}x{py} px per {'metre' if unit == 1 else 'unit'}"
        info["chunks"].append(entry)
    return info


def chunk_png(width, height, rgb, text=None):
    """Build a minimal truecolour PNG (used for --demo)."""
    def chunk(ctype, cdata):
        return (struct.pack(">I", len(cdata)) + ctype + cdata +
                struct.pack(">I", zlib.crc32(ctype + cdata) & 0xFFFFFFFF))
    raw = b"".join(b"\x00" + bytes(rgb[y * width * 3:(y + 1) * width * 3])
                   for y in range(height))
    out = bytearray(PNG_SIGNATURE)
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    if text:
        out += chunk(b"tEXt", text.encode("latin-1"))
    out += chunk(b"IDAT", zlib.compress(raw))
    out += chunk(b"IEND", b"")
    return bytes(out)


def make_demo(path):
    width, height = 16, 16
    rgb = []
    for y in range(height):
        for x in range(width):
            rgb.extend([x * 16, y * 16, 128])
    with open(path, "wb") as f:
        f.write(chunk_png(width, height, rgb,
                          text="Software\x00png_metadata_reader demo"))
    return path


def main(argv=None):
    p = argparse.ArgumentParser(description="Read PNG metadata (chunks).")
    p.add_argument("input", nargs="?", help="PNG file to inspect")
    p.add_argument("--demo", action="store_true")
    args = p.parse_args(argv)

    if args.demo or not args.input:
        src = "demo.png"
        make_demo(src)
        print(f"Demo PNG created: {src} (16x16 truecolour, with tEXt chunk)")
    else:
        src = args.input

    info = describe(parse_png(src))
    ihdr = info.get("ihdr", {})
    print(f"PNG: {src}")
    print(f"  Dimensions : {ihdr.get('width')}x{ihdr.get('height')}")
    print(f"  Bit depth  : {ihdr.get('bit_depth')}")
    print(f"  Colour type: {ihdr.get('colour_type')}")
    print(f"  Interlace  : {ihdr.get('interlace')}")
    print(f"  Chunks ({len(info['chunks'])}):")
    for entry in info["chunks"]:
        extra = f" - {entry['text']}" if "text" in entry else ""
        print(f"    {entry['type']:4s}  {entry['size']:>6d} bytes{extra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
