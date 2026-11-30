"""Synthetisiert die komplette Spielmusik als Trap und Hip-Hop (numpy/scipy, keine Fremdsamples).

Jeder Titel ist ein nahtlos schleifender Beat in Stereo, mit japanischen Klangfarben über dem Groove:

  menu     Trap, 140 BPM, a-Moll – 808-Slides, Hi-Hat-Rolls, Glockenmotiv
  intro    düsterer Cinematic-Trap, 70 BPM – lange 808-Sub-Noten, Taiko, Clap mit Hallfahne (Erzähler darüber)
  dojo     Boom-Bap, 90 BPM, d-Moll – geswingte Drums, Koto, Rhodes-Akkorde, Vinylknistern
  sauna    Lo-Fi-Hip-Hop, 76 BPM, F-Dur – weiche Drums, Rhodes, Vinylknistern
  bamboo   Trap, 144 BPM, e-Moll – Shakuhachi-Lead, Koto, Triolen-Hats
  quarry   Drill, 142 BPM, g-Moll – gleitende 808, Metallschläge, Drill-Hats
  rescue   harter Trap, 150 BPM, a-Moll – verzerrte 808, Bläser-Stabs, Taiko-Fills

Bausteine:
  Drums      Kick, 808 (Pitch-Punch, Glide, Sättigung), Clap (Mehrfachimpuls), Snare, Rim, 808-Hi-Hats
             (inharmonische Rechteckschwingungen), Open-Hat, Shaker, Taiko
  Melodie    Koto (Karplus-Strong), Shakuhachi (Atemrauschen, Vibrato, Anblas-Bend), Rhodes, Glocke, Bläser, Pad
  Mix        Busse (drums, bass, music, fx) mit eigenem Hallanteil, Sidechain-Ducking auf die Kick,
             Faltungshall je Kanal (dekorreliert = breit), Lautheitsnormierung und weicher Limiter
Jedes Stück umfasst ganze Takte. Der Ausklang hinter dem Schleifenpunkt wird auf den Anfang gefaltet,
damit Hall und 808 über die Naht weiterklingen statt abzureißen.

Aufruf: python3 gen_music.py [name ...]
Ausgabe: assets/audio/music/<name>.ogg
"""
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

import gen_audio
from gen_audio import SR, TAU, bp, hp, hz, lp, modal, reverb, saturate, tt

OUT = Path(__file__).resolve().parent.parent / "assets" / "audio" / "music"
rng = np.random.default_rng(23)
# Der Hall in gen_audio zieht seine Impulsantworten aus dessen Zufallsquelle: fest setzen = reproduzierbar.
gen_audio.rng = np.random.default_rng(29)


def noise(sec: float) -> np.ndarray:
    return rng.uniform(-1, 1, int(sec * SR))


def _env(n: int, attack: float, release: float) -> np.ndarray:
    e = np.ones(n)
    na, nr = min(int(attack * SR), n // 2), min(int(release * SR), n // 2)
    if na > 0:
        e[:na] = np.linspace(0.0, 1.0, na)
    if nr > 0:
        e[-nr:] *= np.linspace(1.0, 0.0, nr)
    return e


# ------------------------------------------------------------------ Drums

def kick(f0: float = 160.0, f1: float = 48.0, sec: float = 0.42, tau: float = 0.16, drive: float = 2.0) -> np.ndarray:
    """Druckvolle Kick: schneller Pitch-Fall plus kurzer Klick."""
    t = tt(sec)
    f = f1 + (f0 - f1) * np.exp(-t / 0.03)
    body = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / tau)
    click = hp(noise(0.004), 3000) * np.exp(-tt(0.004) / 0.001) * 0.35
    body[: len(click)] += click
    return saturate(body * _env(len(t), 0.001, 0.02), drive)


def b808(f0: float, sec: float, f1: float | None = None, glide_at: float = 0.5, glide_time: float = 0.09,
         decay: float = 1.0, drive: float = 2.4) -> np.ndarray:
    """808-Bass: Sinus mit Pitch-Punch, optionalem Glide zur nächsten Note und Sättigung (hörbar auch auf Handys)."""
    t = tt(sec)
    f = np.full(len(t), f0)
    if f1 is not None:
        g = np.clip((t - glide_at) / glide_time, 0.0, 1.0)
        g = g * g * (3 - 2 * g)
        f = f0 * (f1 / f0) ** g
    f = f * (1.0 + 1.4 * np.exp(-t / 0.016))
    ph = TAU * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.18 * np.sin(2 * ph)) * np.exp(-t / decay)
    return saturate(x * _env(len(t), 0.002, 0.04), drive) * 0.9


def clap(sec: float = 0.45) -> np.ndarray:
    """Clap: vier kurze Rauschimpulse wie mehrere Hände, dann eine Rauschfahne."""
    t = tt(sec)
    x = np.zeros(len(t))
    for d in (0.0, 0.009, 0.019, 0.031):
        i = int(d * SR)
        n = noise(sec)[: len(t) - i]
        x[i:] += n * np.exp(-np.arange(len(n)) / SR / 0.0065)
    x += noise(sec) * np.exp(-t / 0.13) * 0.55 * (t > 0.031)
    return saturate(bp(x, 900, 5200) * 1.6, 1.6)


def snare(f: float = 190.0, sec: float = 0.32, tone: float = 0.6) -> np.ndarray:
    t = tt(sec)
    body = (np.sin(TAU * f * t) * np.exp(-t / 0.07) + 0.5 * np.sin(TAU * f * 1.62 * t) * np.exp(-t / 0.045)) * tone
    rattle = bp(noise(sec), 1500, 9500) * np.exp(-t / 0.1)
    return saturate((body + rattle) * _env(len(t), 0.001, 0.02), 1.8)


def rim(sec: float = 0.09) -> np.ndarray:
    return modal([1720, 820, 2550], sec, [0.018, 0.03, 0.012], [1.0, 0.6, 0.3]) * 0.6 + hp(noise(sec), 4000) * np.exp(-tt(sec) / 0.004) * 0.4


_HAT_FREQS = [205.3, 304.4, 369.6, 522.7, 540.0, 800.0]


def hat(sec: float = 0.07, tau: float = 0.016, cutoff: float = 7500.0) -> np.ndarray:
    """808-Hi-Hat: sechs inharmonische Rechteckschwingungen plus Rauschen, scharf hochpassgefiltert."""
    t = tt(sec)
    metal = sum(np.sign(np.sin(TAU * f * 1.6 * t + i)) for i, f in enumerate(_HAT_FREQS)) / 6.0
    x = hp(metal + 0.6 * noise(sec), cutoff) * np.exp(-t / tau)
    return x * _env(len(t), 0.0005, 0.005)


def open_hat() -> np.ndarray:
    return hat(0.45, 0.13, 6800.0)


def shaker(sec: float = 0.08) -> np.ndarray:
    t = tt(sec)
    return hp(noise(sec), 5500) * np.minimum(t / 0.012, 1.0) * np.exp(-t / 0.025) * 0.6


def taiko(f0: float = 78.0, sec: float = 0.8) -> np.ndarray:
    """Taiko: tiefer Fellschlag mit kurzer Resonanz."""
    t = tt(sec)
    f = f0 * (1.0 + 0.5 * np.exp(-t / 0.02))
    x = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / 0.28)
    x += modal([f0 * 1.58, f0 * 2.3], sec, [0.1, 0.06], [0.4, 0.25])
    x += bp(noise(sec), 200, 1800) * np.exp(-t / 0.03) * 0.5
    return saturate(x, 1.5)


def metal_hit(f: float = 880.0, sec: float = 1.4) -> np.ndarray:
    """Angeschlagener Stahl (Steinbruch): inharmonische Moden, lang ausklingend."""
    return modal([f, f * 1.51, f * 2.32, f * 3.11, f * 4.2], sec, [0.6, 0.4, 0.25, 0.16, 0.1],
                 [1.0, 0.6, 0.4, 0.25, 0.15], detune=1.9) * 0.5


def crackle(sec: float, density: float = 18.0) -> np.ndarray:
    """Vinylknistern: seltene Knackser über leisem Rauschen."""
    n = int(sec * SR)
    x = hp(noise(sec), 3000) * 0.012
    for i in rng.integers(0, n - 50, int(sec * density)):
        x[i:i + 40] += hp(noise(40 / SR), 2500) * rng.uniform(0.05, 0.25) * np.exp(-np.arange(40) / 8.0)
    return x


def riser(sec: float) -> np.ndarray:
    """Rauschanstieg vor dem Schleifenpunkt (führt in den Neuanfang)."""
    t = tt(sec)
    x = noise(sec)
    out = np.zeros(len(t))
    for i, c in enumerate(np.geomspace(500, 9000, 10)):
        w = np.clip(t / sec * 10 - i, 0.0, 1.0)
        out += bp(x, c * 0.7, c * 1.4) * w
    return out * (t / sec) ** 2 * 0.3


# ------------------------------------------------------------------ Melodie

def koto(f: float, sec: float, decay: float = 0.996, bright: float = 0.55) -> np.ndarray:
    """Koto: Karplus-Strong-Saite. Der Block-Ansatz rechnet eine Periode auf einmal."""
    L = max(int(SR / f), 2)
    n = int(sec * SR)
    y = np.zeros(n + L + 1)
    exc = noise(L / SR)
    exc = bright * exc + (1 - bright) * np.convolve(exc, np.ones(4) / 4, "same")
    y[1:L + 1] = exc
    for s in range(L + 1, n + L + 1, L):
        e = min(s + L, n + L + 1)
        y[s:e] = decay * 0.5 * (y[s - L:e - L] + y[s - L - 1:e - L - 1])
    out = y[L + 1:]
    # Zupfgeräusch und leichter Körper.
    out[:200] += hp(noise(200 / SR), 2000) * np.exp(-np.arange(200) / 30.0) * 0.3
    return out * _env(n, 0.001, 0.05)


def flute(f: float, sec: float, vib: float = 5.2, breath: float = 0.28) -> np.ndarray:
    """Shakuhachi: Anblas-Bend von unten, Vibrato, das erst einsetzt, und viel Atem."""
    t = tt(sec)
    bend = 1.0 - 0.035 * np.exp(-t / 0.07)
    vibrato = 1.0 + 0.007 * np.sin(TAU * vib * t) * np.clip((t - 0.25) / 0.4, 0.0, 1.0)
    ph = TAU * np.cumsum(f * bend * vibrato) / SR
    x = np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    x += bp(noise(sec), f * 0.9, min(f * 4.0, 16000)) * breath * (1.0 + 2.0 * np.exp(-t / 0.08))
    return x * _env(len(t), 0.06, min(0.2, sec * 0.4))


def rhodes(f: float, sec: float, tau: float = 1.4) -> np.ndarray:
    """E-Piano: Grundton, abklingende Oktave, kurzer Tine-Anschlag, leichtes Tremolo."""
    t = tt(sec)
    x = np.sin(TAU * f * t) + 0.25 * np.sin(TAU * 2 * f * t) * np.exp(-t / 0.4) + \
        0.12 * np.sin(TAU * 7.1 * f * t) * np.exp(-t / 0.03)
    x *= np.exp(-t / tau) * (1.0 + 0.12 * np.sin(TAU * 4.2 * t))
    return saturate(x * 0.8, 1.3) * _env(len(t), 0.003, 0.15)


def bell(f: float, sec: float, tau: float = 0.9) -> np.ndarray:
    t = tt(sec)
    x = np.sin(TAU * f * t) + 0.45 * np.sin(TAU * f * 2.76 * t) * np.exp(-t / (tau * 0.5)) + \
        0.22 * np.sin(TAU * f * 5.4 * t) * np.exp(-t / (tau * 0.25))
    return x * np.exp(-t / tau) * _env(len(t), 0.002, 0.05)


def _saw(f: float, sec: float) -> np.ndarray:
    t = tt(sec)
    out = np.zeros(len(t))
    k = 1
    while f * k < min(SR / 2.2, 9000):
        out += np.sin(TAU * f * k * t) / k
        k += 1
    return out


def brass(f: float, sec: float) -> np.ndarray:
    """Bläser-Stab: zwei verstimmte Sägezähne, Filter öffnet und schließt."""
    x = _saw(f, sec) + _saw(f * 1.006, sec)
    t = tt(sec)
    x = lp(x * (0.5 + 0.5 * np.exp(-t / 0.08)), 2600)
    return saturate(x * 0.5, 1.6) * _env(len(t), 0.01, min(0.12, sec * 0.5))


def pad(freqs, sec: float, damp: float = 1800.0, attack: float = 1.0, release: float = 1.4) -> np.ndarray:
    out = np.zeros(int(sec * SR))
    for f in freqs:
        for d in (-0.6, 0.0, 0.6):
            out += _saw(f + d, sec)
    out /= max(len(freqs) * 3, 1)
    return lp(out, damp) * _env(len(out), attack, release)


def sub_bass(f: float, sec: float, tau: float = 0.6) -> np.ndarray:
    """Weicher Hip-Hop-Bass (Boom-Bap, Lo-Fi): Sinus mit etwas Oberton."""
    t = tt(sec)
    ph = TAU * f * t
    return saturate((np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.exp(-t / tau), 1.6) * _env(len(t), 0.004, 0.05)


# ------------------------------------------------------------------ Mix

class Beat:
    """Takt-Raster, Stereo-Busse und Renderer für einen schleifenden Beat."""

    BUSES = ("drums", "bass", "music", "fx")

    def __init__(self, bpm: float, bars: int, swing: float = 0.0, tail: float = 3.0):
        self.s16 = 60.0 / bpm / 4.0
        self.bar = 16 * self.s16
        self.bars = bars
        self.swing = swing
        self.sec = bars * self.bar
        n = int((self.sec + tail) * SR)
        self.bus = {b: np.zeros((n, 2)) for b in self.BUSES}
        self.kicks: list[float] = []

    def t(self, bar: float, step: float = 0.0) -> float:
        """Zeitpunkt eines 16tel-Schritts; ungerade 16tel werden um `swing` verzögert."""
        sw = self.swing * self.s16 if int(step) % 2 == 1 and float(step).is_integer() else 0.0
        return bar * self.bar + step * self.s16 + sw

    def add(self, x: np.ndarray, at: float, gain: float = 1.0, pan: float = 0.0, bus: str = "music") -> None:
        buf = self.bus[bus]
        i = int(round(at * SR))
        if i >= len(buf) or i < 0:
            return
        n = min(len(x), len(buf) - i)
        th = (pan + 1.0) * np.pi / 4.0
        buf[i:i + n, 0] += x[:n] * gain * np.cos(th) * np.sqrt(2)
        buf[i:i + n, 1] += x[:n] * gain * np.sin(th) * np.sqrt(2)

    def kick(self, at: float, x: np.ndarray, gain: float = 1.0) -> None:
        self.kicks.append(at)
        self.add(x, at, gain, 0.0, "drums")

    def render(self, sends: dict | None = None, duck: float = 0.4, room: float = 1.8, damp: float = 3800.0,
               loudness: float = 0.2, gains: dict | None = None) -> np.ndarray:
        sends = {"drums": 0.1, "bass": 0.0, "music": 0.32, "fx": 0.45} | (sends or {})
        # Pegel je Bus: Die 808 trägt viel Energie, würde aber sonst Melodie und Hats unter sich begraben.
        gains = {"drums": 1.0, "bass": 0.5, "music": 1.6, "fx": 1.0} | (gains or {})
        n_total = len(self.bus["music"])
        # Sidechain: Musik und FX atmen mit der Kick (das typische Pumpen).
        env = np.ones(n_total)
        win = int(0.35 * SR)
        shape = 1.0 - duck * np.exp(-np.arange(win) / (0.09 * SR))
        for k in self.kicks:
            for kk in (k, k + self.sec):
                i = int(kk * SR)
                if i < n_total:
                    m = min(win, n_total - i)
                    env[i:i + m] = np.minimum(env[i:i + m], shape[:m])
        mix = np.zeros((n_total, 2))
        for name, buf in self.bus.items():
            buf = buf * gains.get(name, 1.0)
            if name in ("music", "fx"):
                buf = buf * env[:, None]
            wet = sends.get(name, 0.0)
            if wet > 0 and np.abs(buf).max() > 0:
                buf = np.stack([reverb(buf[:, c], room, wet, damp) for c in range(2)], axis=1)
            mix += buf
        n = int(self.sec * SR)
        out = mix[:n].copy()
        out[: n_total - n] += mix[n:]
        # Lautheit angleichen, dann weich begrenzen.
        rms = np.sqrt(np.mean(out ** 2))
        out *= loudness / max(rms, 1e-6)
        out = np.tanh(out * 1.15) / np.tanh(1.15)
        return out / max(np.abs(out).max(), 1e-6) * 0.92


# ------------------------------------------------------------------ Muster

def hats(b: Beat, bars, mode: str = "trap", gain: float = 0.32, roll_every: int = 2, cutoff: float = 7500.0) -> None:
    """Hi-Hats. trap: Achtel mit Sechzehntel-, Triolen- und 32stel-Rolls; boom: geswingte Achtel mit Ghost-Notes;
    drill: Triolen-Gerüst mit Lücken."""
    closed = hat(cutoff=cutoff)
    gain *= 1.8
    for bar in bars:
        if mode == "boom":
            for s in range(0, 16, 2):
                b.add(closed, b.t(bar, s), gain * (1.0 if s % 4 == 0 else 0.7), 0.25, "drums")
                if rng.random() < 0.35:
                    b.add(closed, b.t(bar, s + 1), gain * 0.35, 0.25, "drums")
            continue
        if mode == "drill":
            for k in range(12):
                if k in (2, 5, 8) and rng.random() < 0.6:
                    continue
                b.add(closed, b.bar * bar + k * b.bar / 12, gain * (1.0 if k % 3 == 0 else 0.65), 0.2, "drums")
            continue
        roll = roll_every and (bar % roll_every == roll_every - 1)
        for s in range(0, 16, 2):
            b.add(closed, b.t(bar, s), gain * (1.0 if s % 4 == 0 else 0.72), 0.22, "drums")
        if not roll:
            b.add(closed, b.t(bar, 7), gain * 0.5, 0.22, "drums")
            continue
        kind = rng.choice(["sixteen", "triplet", "thirtytwo"])
        if kind == "sixteen":
            for s in (9, 11, 13, 15):
                b.add(closed, b.t(bar, s), gain * 0.55, 0.22, "drums")
        elif kind == "triplet":
            for k in range(6):
                b.add(closed, b.t(bar, 12) + k * b.s16 * 4 / 6, gain * (0.5 + 0.08 * k), -0.15 + 0.07 * k, "drums")
        else:
            for k in range(8):
                b.add(closed, b.t(bar, 14) + k * b.s16 / 4, gain * (0.35 + 0.08 * k), 0.22, "drums")


def chord_808(b: Beat, bar: int, notes: list[tuple], gain: float = 0.9, decay: float = 1.0, drive: float = 2.4,
              with_kick: bool = True, kick_gain: float = 0.8) -> None:
    """808-Linie eines Takts: (Schritt, MIDI, Länge in 16teln, optional Glide-Ziel-MIDI). Die Kick liegt darauf."""
    for entry in notes:
        step, m, length = entry[:3]
        glide = entry[3] if len(entry) > 3 else None
        sec = length * b.s16
        at = b.t(bar, step)
        x = b808(hz(m), sec + 0.05, hz(glide) if glide else None, glide_at=sec * 0.6, decay=decay, drive=drive)
        b.add(x, at, gain, 0.0, "bass")
        if with_kick:
            b.kick(at, kick(), kick_gain)


def melody(b: Beat, bar: int, notes: list[tuple], voice, gain: float, pan: float = 0.0, **kw) -> None:
    """(Schritt, MIDI, Länge in 16teln) auf den Musik-Bus."""
    for step, m, length in notes:
        b.add(voice(hz(m), length * b.s16 + 0.4, **kw), b.t(bar, step), gain, pan)


# ------------------------------------------------------------------ Stücke

AM_MOTIF = [(0, 76, 3), (3, 74, 3), (6, 72, 2), (8, 69, 4), (14, 72, 2), (16, 76, 3), (19, 79, 3), (22, 76, 2),
            (24, 74, 4), (28, 72, 4)]
E_MOTIF = [(0, 76, 3), (3, 74, 3), (6, 71, 2), (8, 68, 4), (14, 71, 2), (16, 76, 3), (19, 80, 3), (22, 76, 2),
           (24, 74, 4), (28, 71, 4)]


def _split(motif, half):
    """Zwei-Takt-Motiv in den ersten (0) oder zweiten (1) Takt teilen."""
    return [(s - 16 * half, m, d) for s, m, d in motif if 16 * half <= s < 16 * (half + 1)]


def music_menu() -> np.ndarray:
    """Trap, 140 BPM, a-Moll. Takt 1–4 nur Glocken, Pad und Hats, dann setzen 808 und Clap ein."""
    b = Beat(140, 16)
    chords = [(33, [57, 60, 64], AM_MOTIF), (29, [53, 57, 60], AM_MOTIF), (38, [50, 53, 57], AM_MOTIF),
              (40, [52, 56, 59], E_MOTIF)]
    for bar in range(16):
        root, ch, motif = chords[(bar // 2) % 4]
        nxt = chords[((bar + 1) // 2) % 4][0]
        if bar % 2 == 0:
            b.add(pad([hz(m) for m in ch], b.bar * 2 + 0.6, 1600), b.t(bar), 0.22, 0.0)
        melody(b, bar, _split(motif, bar % 2), bell, 0.2 if bar >= 4 else 0.26, -0.25, tau=0.6)
        melody(b, bar, [(s, m - 12, d) for s, m, d in _split(motif, bar % 2)[::2]], koto, 0.12, 0.35)
        if bar >= 4:
            line = [(0, root, 6), (7, root, 3), (10, root, 6, nxt if bar % 2 else None)]
            if bar % 4 == 3:
                line = [(0, root, 6), (7, root + 12, 2), (10, root, 3), (13, root + 7, 3, nxt)]
            chord_808(b, bar, line, 0.95)
            b.add(clap(), b.t(bar, 8), 0.55, 0.0, "drums")
            b.add(snare(), b.t(bar, 8), 0.25, 0.0, "drums")
        if bar >= 2:
            hats(b, [bar], "trap", 0.26)
        if bar in (7, 15):
            b.add(open_hat(), b.t(bar, 14), 0.2, -0.3, "drums")
    b.add(riser(b.bar), b.t(15), 0.5, 0.0, "fx")
    return b.render(duck=0.35)


def music_intro() -> np.ndarray:
    """Düsterer Cinematic-Trap, 70 BPM. Sparsam, damit der Erzähler darüber verständlich bleibt."""
    b = Beat(70, 12)
    prog = [(33, [57, 60, 64]), (33, [57, 60, 64]), (29, [53, 57, 60]), (29, [53, 57, 60]), (38, [50, 53, 57]),
            (38, [50, 53, 57]), (28, [52, 56, 59]), (28, [52, 56, 59]), (33, [57, 60, 64]), (33, [57, 60, 64]),
            (29, [53, 57, 60]), (28, [52, 56, 59])]
    for bar, (root, ch) in enumerate(prog):
        b.add(pad([hz(m) for m in ch] + [hz(ch[0] - 12)], b.bar + 0.8, 1200, 1.5, 1.8), b.t(bar), 0.3)
        nxt = prog[(bar + 1) % len(prog)][0]
        line = [(0, root, 10), (11, root, 5, nxt if nxt != root else None)]
        chord_808(b, bar, line, 0.8, decay=1.8, drive=1.8, kick_gain=0.6)
        b.add(taiko(70), b.t(bar, 0), 0.4, -0.2, "drums")
        b.add(taiko(62), b.t(bar, 6), 0.28, 0.2, "drums")
        b.add(clap(), b.t(bar, 8), 0.45, 0.0, "fx")
        if bar >= 2:
            hats(b, [bar], "trap", 0.15, roll_every=4)
        if bar % 2 == 0:
            for i, (s, m) in enumerate([(0, 76), (6, 74), (10, 72), (14, 69)]):
                b.add(bell(hz(m), 2.6, 1.2), b.t(bar, s), 0.13, 0.3 - 0.15 * i)
    return b.render({"fx": 0.6, "music": 0.4}, duck=0.25, room=2.6, damp=2600, loudness=0.17,
                    gains={"bass": 0.35, "music": 2.0})


def music_dojo() -> np.ndarray:
    """Boom-Bap, 90 BPM, d-Moll: geswingte Drums, Koto-Riff, Rhodes-Akkorde, Vinylknistern."""
    b = Beat(90, 16, swing=0.28)
    chords = [(38, [50, 53, 57, 60, 64]), (34, [46, 50, 53, 57]), (31, [43, 46, 50, 53, 57]), (33, [45, 49, 52, 55, 58])]
    riff = [[(0, 74, 2), (3, 77, 2), (6, 79, 2), (8, 81, 3), (12, 77, 2), (14, 74, 2)],
            [(0, 74, 2), (3, 72, 2), (6, 69, 3), (10, 72, 2), (12, 74, 4)]]
    for bar in range(16):
        root, ch = chords[bar % 4]
        for i, m in enumerate(ch):
            b.add(rhodes(hz(m), b.bar * 0.95), b.t(bar, 0) + i * 0.012, 0.11, -0.3 + 0.15 * i)
        b.add(rhodes(hz(ch[-1]), b.bar * 0.4), b.t(bar, 10), 0.07, 0.3)
        b.add(sub_bass(hz(root), b.s16 * 7), b.t(bar, 0), 0.75, 0.0, "bass")
        b.add(sub_bass(hz(root), b.s16 * 3), b.t(bar, 7), 0.6, 0.0, "bass")
        b.add(sub_bass(hz(root + 7 if bar % 2 else root + 12), b.s16 * 4), b.t(bar, 10), 0.55, 0.0, "bass")
        for s, g in ((0, 0.9), (7, 0.55), (10, 0.75)):
            b.kick(b.t(bar, s), kick(130, 50, 0.35, 0.12, 1.6), g)
        if bar % 4 == 3:
            b.kick(b.t(bar, 15), kick(130, 50, 0.3, 0.1, 1.6), 0.45)
        for s in (4, 12):
            b.add(snare(200, 0.3, 0.7), b.t(bar, s), 0.62, 0.05, "drums")
        b.add(rim(), b.t(bar, 14), 0.18, -0.4, "drums")
        hats(b, [bar], "boom", 0.24)
        if bar >= 4:
            melody(b, bar, riff[bar % 2], koto, 0.34, 0.25, bright=0.5)
    b.add(crackle(b.sec), 0.0, 1.0, 0.0, "fx")
    x = b.render({"drums": 0.12, "music": 0.25, "fx": 0.0}, duck=0.2, room=1.2, damp=3200)
    return x


def music_sauna() -> np.ndarray:
    """Lo-Fi-Hip-Hop, 76 BPM, F-Dur: weiche Kick, Rimshot, Rhodes, Glocke, Vinylknistern, gedämpfte Höhen."""
    b = Beat(76, 16, swing=0.22)
    chords = [(41, [53, 57, 60, 64]), (40, [52, 55, 59, 62]), (38, [50, 53, 57, 60]), (36, [48, 52, 55, 59])]
    line = [(2, 72, 2), (4, 69, 2), (8, 67, 3), (12, 64, 2)]
    for bar in range(16):
        root, ch = chords[bar % 4]
        for i, m in enumerate(ch):
            b.add(rhodes(hz(m), b.bar * 0.98, 2.0), b.t(bar, 0) + i * 0.02, 0.12, -0.25 + 0.17 * i)
        b.add(sub_bass(hz(root), b.s16 * 6, 0.9), b.t(bar, 0), 0.6, 0.0, "bass")
        b.add(sub_bass(hz(root + 7), b.s16 * 4, 0.6), b.t(bar, 10), 0.45, 0.0, "bass")
        if bar >= 2:
            b.kick(b.t(bar, 0), kick(110, 46, 0.4, 0.13, 1.3), 0.6)
            b.kick(b.t(bar, 9), kick(110, 46, 0.3, 0.1, 1.3), 0.4)
            b.add(lp(rim(), 5000), b.t(bar, 4), 0.32, 0.1, "drums")
            b.add(lp(snare(210, 0.3, 0.4), 4500), b.t(bar, 12), 0.38, 0.0, "drums")
            hats(b, [bar], "boom", 0.12, cutoff=6500)
        if bar % 2 == 1:
            melody(b, bar, line, bell, 0.12, 0.3, tau=1.1)
    b.add(crackle(b.sec, 24), 0.0, 1.2, 0.0, "fx")
    x = b.render({"music": 0.38, "fx": 0.0, "drums": 0.15}, duck=0.18, room=2.0, damp=2600, loudness=0.17)
    return np.stack([lp(x[:, c], 6500) for c in range(2)], axis=1)


def music_bamboo() -> np.ndarray:
    """Trap, 144 BPM, e-Moll: Shakuhachi über Koto-Arpeggio, 808-Slides, Triolen-Hats, Shaker."""
    b = Beat(144, 16)
    chords = [(28, [52, 55, 59]), (36, [48, 52, 55]), (33, [45, 48, 52]), (35, [47, 51, 54])]
    arp = [0, 2, 1, 2, 0, 2, 1, 2]
    lead = [[(0, 76, 6), (6, 79, 2), (8, 78, 4), (12, 76, 4)], [(0, 74, 8), (10, 71, 6)],
            [(0, 72, 4), (4, 74, 2), (6, 76, 6), (12, 79, 4)], [(0, 78, 10), (12, 75, 4)]]
    for bar in range(16):
        root, ch = chords[(bar // 2) % 4]
        nxt = chords[((bar + 1) // 2) % 4][0]
        for i in range(8):
            m = ch[arp[i]] + 12
            b.add(koto(hz(m), 0.8), b.t(bar, i * 2), 0.17 if i % 2 else 0.22, 0.4 if i % 2 else -0.1)
        if bar % 2 == 0:
            b.add(pad([hz(m) for m in ch], b.bar * 2 + 0.5, 1300), b.t(bar), 0.16)
        if bar >= 4:
            line = [(0, root, 5), (6, root, 4), (11, root, 5, nxt if bar % 2 else root + 12)]
            chord_808(b, bar, line, 0.9)
            b.add(clap(), b.t(bar, 8), 0.5, 0.0, "drums")
            melody(b, bar, lead[(bar // 2) % 4] if bar % 2 == 0 else [], flute, 0.3, -0.15)
        hats(b, [bar], "trap", 0.24 if bar >= 2 else 0.14)
        for s in range(0, 16, 2):
            b.add(shaker(), b.t(bar, s + 1), 0.16, -0.5, "drums")
    b.add(riser(b.bar), b.t(15), 0.4, 0.0, "fx")
    return b.render({"music": 0.36}, duck=0.35, room=2.0)


def music_quarry() -> np.ndarray:
    """Drill, 142 BPM, g-Moll: gleitende 808, Snare auf der Vier, Triolen-Hats mit Lücken, Metallschläge."""
    b = Beat(142, 16)
    chords = [(31, [55, 58, 62]), (27, [51, 55, 58]), (36, [48, 51, 55]), (38, [50, 54, 57])]
    for bar in range(16):
        root, ch = chords[(bar // 2) % 4]
        nxt = chords[((bar + 1) // 2) % 4][0]
        if bar % 2 == 0:
            b.add(pad([hz(m) for m in ch] + [hz(ch[0] + 12)], b.bar * 2 + 0.5, 1100, 0.6, 1.0), b.t(bar), 0.24)
        # Drill-Bass: viele Slides, auch innerhalb des Takts.
        line = [(0, root, 3, root + 12), (3, root + 12, 3, root), (8, root, 4), (13, root + 3, 3, nxt)]
        chord_808(b, bar, line, 0.85, decay=0.9, drive=3.0, with_kick=False)
        b.kick(b.t(bar, 0), kick(150, 45), 0.85)
        b.kick(b.t(bar, 13 if bar % 2 else 6), kick(150, 45), 0.6)
        b.add(snare(220, 0.3, 0.5), b.t(bar, 8), 0.5, 0.0, "drums")
        b.add(clap(), b.t(bar, 8), 0.4, 0.0, "drums")
        if bar % 2 == 1:
            b.add(snare(220, 0.25, 0.4), b.t(bar, 14), 0.22, 0.2, "drums")
        hats(b, [bar], "drill", 0.24)
        if bar % 4 == 0:
            b.add(metal_hit(780 + 40 * (bar % 3)), b.t(bar, 0), 0.22, -0.45, "fx")
        if bar % 4 == 2:
            b.add(metal_hit(1040), b.t(bar, 10), 0.16, 0.45, "fx")
        if bar >= 8 and bar % 2 == 0:
            for i, (s, m) in enumerate([(0, 79), (3, 77), (6, 74), (10, 70), (12, 74)]):
                b.add(bell(hz(m), 1.4, 0.6), b.t(bar, s), 0.14, -0.2 + 0.1 * i)
    b.add(riser(b.bar), b.t(15), 0.35, 0.0, "fx")
    return b.render({"fx": 0.5, "music": 0.3}, duck=0.35, room=2.4, damp=3000, gains={"bass": 0.4, "music": 2.0})


def music_rescue() -> np.ndarray:
    """Harter Trap, 150 BPM, a-Moll: verzerrte 808, Bläser-Stabs, Taiko-Fills, dichte Hats."""
    b = Beat(150, 16)
    chords = [(33, [57, 60, 64]), (31, [55, 59, 62]), (29, [53, 57, 60]), (28, [52, 56, 59])]
    for bar in range(16):
        root, ch = chords[bar % 4]
        nxt = chords[(bar + 1) % 4][0]
        for s, d in ((0, 2), (3, 2), (6, 3)):
            for m in ch:
                b.add(brass(hz(m), d * b.s16), b.t(bar, s), 0.1, -0.2 if m == ch[0] else 0.2)
        line = [(0, root, 3), (3, root, 3), (8, root, 4), (12, root + 12, 4, nxt)]
        chord_808(b, bar, line, 0.9, decay=0.7, drive=3.4)
        b.add(clap(), b.t(bar, 8), 0.55, 0.0, "drums")
        b.add(snare(), b.t(bar, 8), 0.3, 0.0, "drums")
        hats(b, [bar], "trap", 0.26, roll_every=1)
        if bar % 4 == 3:
            for k, s in enumerate((12, 13, 14, 15)):
                b.add(taiko(80 - 4 * k), b.t(bar, s), 0.35, -0.3 + 0.2 * k, "drums")
        if bar % 2 == 1:
            for i, m in enumerate((69, 72, 76, 81)):
                b.add(bell(hz(m), 0.9, 0.4), b.t(bar, 8 + 2 * i), 0.14, 0.35)
    b.add(riser(b.bar), b.t(15), 0.5, 0.0, "fx")
    return b.render({"music": 0.25}, duck=0.3, room=1.6, gains={"bass": 0.33, "music": 2.4})


MUSIC = {
    "menu": music_menu,
    "intro": music_intro,
    "dojo": music_dojo,
    "sauna": music_sauna,
    "bamboo": music_bamboo,
    "quarry": music_quarry,
    "rescue": music_rescue,
}


def write_ogg(path: Path, x: np.ndarray) -> None:
    """Stereo-WAV zwischenspeichern und als Vorbis kodieren (Godot lädt .ogg direkt)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav = Path(tmp.name)
    x16 = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(x16.reshape(-1).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-c:a", "libvorbis", "-q:a", "6",
                    str(path)], check=True)
    wav.unlink(missing_ok=True)


def main() -> None:
    only = set(sys.argv[1:])
    for name, fn in MUSIC.items():
        if only and name not in only:
            continue
        x = fn()
        out = OUT / f"{name}.ogg"
        write_ogg(out, x)
        print("music", name, "%.1fs" % (len(x) / SR), out, flush=True)


if __name__ == "__main__":
    main()
