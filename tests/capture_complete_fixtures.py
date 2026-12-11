"""Locked public-adapter fixtures. No real browser, network or internal patching."""
import struct
import zlib
from dataclasses import replace

from website_downloader.capture import DocumentSnapshot, PageSnapshot, ResourceSnapshot

URL = "https://example.test/"
RED = b".red { color: #d00000; border-color: #d00000; }"
BLUE = b".blue { color: #0000d0; border-color: #0000d0; }"
def png_chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xffffffff)


# Deterministic valid 1x1 RGB PNG; synthetic image, not real-browser proof.
PNG = (b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
       + png_chunk(b"IDAT", zlib.compress(b"\x00\x12\x34\x56")) + png_chunk(b"IEND", b""))


class ManualClock:
    def __init__(self):
        self.seconds = 0.0

    def __call__(self):
        return self.seconds


class FixtureAdapter:
    def __init__(self, pages, *, clock=None, advance=0):
        self.pages, self.clock, self.advance = pages, clock, advance
        self.calls = []

    def capture(self, url, mode, remaining_seconds):
        self.calls.append((url, mode))
        if self.clock is not None:
            self.clock.seconds += self.advance
        return replace(self.pages[url], requested_url=url, mode=mode)


def reference_page(url=URL, links=()):
    raw = b'<!doctype html><html><head><link rel="stylesheet" href="/red.css"><link rel="stylesheet" href="/blue.css"></head><body><h1 class="red">Original</h1><p class="blue">Reference</p></body></html>'
    return PageSnapshot(url, url, "desktop", (
        DocumentSnapshot("main", url, url, raw, raw.decode("utf-8")),
    ), resources=(ResourceSnapshot(URL + "red.css", RED, "text/css"), ResourceSnapshot(URL + "blue.css", BLUE, "text/css")), links=tuple(links), screenshot=PNG)


def framed_page():
    raw = b'<!doctype html><html><body><h1>Wrapper preserved</h1><iframe id="preview" src="/embed/"></iframe></body></html>'
    frame_raw = b'<html><body><h2>Before execution</h2><iframe id="nested" srcdoc="Before nested"></iframe></body></html>'
    frame_rendered = '<html><body><h2>Rendered after execution</h2><img src="images/lazy.svg"><iframe id="nested" srcdoc="Before nested"></iframe></body></html>'
    nested_rendered = '<html><body><p>Nested rendered late</p></body></html>'
    return PageSnapshot(URL, URL, "desktop", (
        DocumentSnapshot("main", URL, URL, raw, raw.decode()),
        DocumentSnapshot("preview", URL + "embed/", URL + "embed/", frame_raw, frame_rendered, parent_id="main"),
        DocumentSnapshot("nested", "about:srcdoc", URL + "embed/", b"Before nested", nested_rendered, parent_id="preview", source_kind="srcdoc"),
    ), resources=(ResourceSnapshot(URL + "embed/images/lazy.svg", b'<svg xmlns="http://www.w3.org/2000/svg"/>', "image/svg+xml"),), screenshot=PNG)
