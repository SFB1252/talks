"""Cut a short, openly licensed speech excerpt for the high-throughput deck.

Source: LibriVox recording of *Alice's Adventures in Wonderland* (chapter 1),
read by a volunteer and released into the public domain. The full chapter is
about 5 MB; the deck only needs 30 seconds, so this script decodes the first
30 s, downmixes to mono, resamples to 16 kHz, and writes a small WAV.

    python scripts/make-audio-excerpt.py

Requires soundfile and scipy. The download is cached in the temp directory and
is not needed again once data/wonderland_excerpt.wav exists.
"""

from __future__ import annotations

import sys
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
WORKSHOP = HERE.parent
OUT = WORKSHOP / "data" / "wonderland_excerpt.wav"

URL = (
    "https://archive.org/download/alice_in_wonderland_librivox/"
    "wonderland_ch_01_64kb.mp3"
)
SECONDS = 30
TARGET_SR = 16_000


def download(url: str) -> Path:
    cache = Path(tempfile.gettempdir()) / "wonderland_ch_01_64kb.mp3"
    if cache.exists():
        return cache
    print(f"Downloading {url}")
    urllib.request.urlretrieve(url, cache)
    return cache


def main() -> None:
    source = download(URL)
    info = sf.info(str(source))
    frames = int(SECONDS * info.samplerate)
    audio, sr = sf.read(str(source), frames=frames, dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)

    # 24 kHz -> 16 kHz, keeping the pitch and the formants intact.
    audio = resample_poly(audio, TARGET_SR, sr)
    audio = audio / max(np.abs(audio).max(), 1e-9) * 0.98

    OUT.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(OUT), audio, TARGET_SR, subtype="PCM_16")

    print(f"Read {info.duration:.1f} s of {info.samplerate} Hz audio")
    print(f"Wrote {OUT.relative_to(WORKSHOP)}: {len(audio)} samples at {TARGET_SR} Hz")


if __name__ == "__main__":
    sys.exit(main())
