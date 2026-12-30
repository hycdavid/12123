---
name: audio-mastering-skill
description: Master authorized audio using objective loudness and true-peak checks, optional stem-based editing, and non-destructive WAV export with source provenance. Use for audio mastering, release preparation, and technical audio quality checks.
---
# Audio mastering

1. Confirm that the user is authorized to edit the source; keep the original intact. Never treat mastering as evidence of authorship or a substitute for required source disclosure.
2. Inspect the input with FFprobe. Listen for clipping, noise, imbalance, or artifacts. Prefer mastering the original mix; separate stems only with an explicit need and authorized tooling. If using Demucs, listen to vocal/accompaniment and compare the recombined mix against the original before adopting it. Optional gentle accompaniment reverb or shelf EQ is a creative starting point, not a mandatory repair.
3. If independently separated stems are already aligned and authorized, run `python scripts/stem_mix.py ORIGINAL VOCALS ACCOMPANIMENT OUTPUT.wav` for recombination, optional `--shelf-db` after listening. Otherwise run `python scripts/master.py INPUT OUTPUT.wav`. The default is −14 LUFS integrated, true peak ceiling −1 dBTP, 48 kHz stereo 24-bit PCM; choose delivery specs based on the actual destination, not a claimed guarantee. For a user-authorized edited mix, use `--authorized-working-mix MIX.wav` while retaining the original as INPUT.
4. The script independently measures the output, checks codec/sample rate/channels/bit depth and refuses out-of-tolerance export. Keep the original plus the generated `.wav.provenance.json`; metadata handling is container-dependent. Preserve attribution, provenance and any required AI-origin disclosures.
5. Listen and compare before calling the file release-ready. Do not claim that numeric tests establish perceptual quality or platform acceptance.
