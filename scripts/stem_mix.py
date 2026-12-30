#!/usr/bin/env python3
"""Recombine authorized aligned vocal and accompaniment stems with optional gentle EQ."""
import argparse, math, tempfile
from pathlib import Path
from master import master, probe, run

def remix(original, vocal, accompaniment, output, shelf_db=0.0, shelf_hz=12000.0):
    original, vocal, accompaniment, output = map(Path,(original,vocal,accompaniment,output))
    if not (-6 <= shelf_db <= 6 and 1000 <= shelf_hz <= 18000): raise ValueError('Shelf outside supported range')
    durations=[float(probe(p)['format']['duration']) for p in (original,vocal,accompaniment)]
    if max(durations)-min(durations)>0.05: raise ValueError('Stem durations differ; align stems manually before remix')
    if output.exists() or output.with_suffix('.wav.provenance.json').exists(): raise FileExistsError('Output already exists')
    with tempfile.TemporaryDirectory() as td:
        mix=Path(td)/'working_mix.wav'
        filters=f'[0:a]aresample=48000,aformat=channel_layouts=stereo[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,treble=f={shelf_hz}:g={shelf_db}[a];[v][a]amix=inputs=2:normalize=0:duration=shortest[mix]'
        run('ffmpeg','-v','error','-n','-i',str(vocal),'-i',str(accompaniment),'-filter_complex',filters,'-map','[mix]','-c:a','pcm_f32le',str(mix))
        return master(original,output,audio_source=mix)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('original'); p.add_argument('vocal'); p.add_argument('accompaniment'); p.add_argument('output'); p.add_argument('--shelf-db',type=float,default=0); p.add_argument('--shelf-hz',type=float,default=12000); a=p.parse_args(); print(remix(a.original,a.vocal,a.accompaniment,a.output,a.shelf_db,a.shelf_hz))
if __name__=='__main__': main()
