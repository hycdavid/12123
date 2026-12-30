# Audio Mastering Skill / 音频母带处理 Skill

A small, non-destructive audio preparation workflow derived from a personal December 2026 mastering prototype. The public candidate focuses on audio quality, source traceability and objective export checks. It is new as a public project and has no claimed adoption metrics.

- Local FFmpeg two-pass integrated loudness normalization and independent output measurement
- WAV PCM 24-bit stereo export with configurable sample rate and target
- Optional aligned vocal/accompaniment stem recombination with gentle accompaniment high-shelf EQ; separation uses separately installed tools
- Source file hash and metadata recorded in a provenance sidecar; no source overwrite

Requires Python 3.11+ and FFmpeg/FFprobe on PATH. No network, account, API or model is required for the mastering script.

```bash
python scripts/master.py input.wav output.wav
python scripts/stem_mix.py original.wav vocals.wav accompaniment.wav master.wav --shelf-db -1.5
python -m unittest discover -s tests -v
```

Only process authorized material. Original metadata may not be fully representable in WAV; the original must be retained, and applicable source/AI disclosures remain necessary. The project does not offer detection bypass or platform acceptance guarantees. It does not bundle recordings or model weights. Optional Demucs and other editing tools have their own licenses and installation requirements. Listening and source authorization remain separate from numeric technical checks.

License: MIT (see LICENSE).
