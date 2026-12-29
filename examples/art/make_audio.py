"""Synthesize wind, boot crunches and a short locator pulse with no samples."""
import math
from pathlib import Path
import random
import struct
import wave

root = Path(__file__).resolve().parents[1] / "last-light"
rng = random.Random(480)
rate = 22050
for name, seconds in (("wind", 12), ("step", .23), ("signal", .35)):
    data = bytearray()
    noise = 0
    for i in range(int(rate * seconds)):
        t = i / rate
        noise = .95 * noise + .05 * rng.uniform(-1, 1)
        if name == "wind":
            value = noise * (.55 + .26 * math.cos(t * math.pi / 3))
        elif name == "step":
            value = (noise * 2 + .09 * rng.uniform(-1, 1)) * math.exp(-17 * t)
        else:
            value = .15 * math.sin(2 * math.pi * t * 830) * math.exp(-10 * t)
        value *= min(1, t * 100, (seconds - t) * 100)
        data.extend(struct.pack("<h", int(30000 * max(-1, min(1, value)))))
    with wave.open(str(root / (name + ".wav")), "wb") as audio:
        audio.setparams((1, 2, rate, 0, "NONE", ""))
        audio.writeframes(data)
