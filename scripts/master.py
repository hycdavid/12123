#!/usr/bin/env python3
"""Master a user-authorized audio file; retain original and provenance."""
import argparse, hashlib, json, math, re, subprocess, tempfile
from pathlib import Path

def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, encoding='utf-8', errors='replace')

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def probe(path):
    return json.loads(run('ffprobe','-v','error','-print_format','json','-show_format','-show_streams',str(path)).stdout)

def measure(path, lufs, tp, lra):
    p=run('ffmpeg','-hide_banner','-nostats','-i',str(path),'-vn','-af',f'loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json','-f','null','-')
    matches=re.findall(r'\{[^{}]*"input_i"[^{}]*\}',p.stderr,re.S)
    if not matches: raise RuntimeError('Missing loudness measurements')
    s=json.loads(matches[-1]); keys=('input_i','input_tp','input_lra','input_thresh','target_offset')
    if not all(math.isfinite(float(s[k])) for k in keys): raise ValueError('Silent or invalid audio: finite measurements required')
    return s

def master(source, destination, lufs=-14.0, tp=-1.0, lra=11.0, sample_rate=48000, audio_source=None):
    source=Path(source).resolve(); destination=Path(destination).resolve(); audio_source=Path(audio_source).resolve() if audio_source else source
    if not source.is_file() or not audio_source.is_file(): raise FileNotFoundError('Source file missing')
    if destination.suffix.lower()!='.wav': raise ValueError('Output must be WAV')
    manifest=destination.with_suffix('.wav.provenance.json')
    if destination.exists() or manifest.exists() or source==destination: raise FileExistsError('Refusing to overwrite an existing file')
    if not (-30<=lufs<=-10 and -8<=tp<=-0.3 and 1<=lra<=20 and sample_rate in (44100,48000,96000)): raise ValueError('Unsupported mastering parameters')
    original=probe(source); before_hash=sha(source); before=measure(audio_source,lufs,tp,lra)
    af=(f'loudnorm=I={lufs}:TP={tp}:LRA={lra}:measured_I={before["input_i"]}:measured_TP={before["input_tp"]}:measured_LRA={before["input_lra"]}:measured_thresh={before["input_thresh"]}:offset={before["target_offset"]}:linear=true:print_format=json')
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as td:
        tmp=Path(td)/'master.wav'
        # Map metadata from the original, even if the working mix is derived from stems.
        run('ffmpeg','-n','-hide_banner','-i',str(audio_source),'-i',str(source),'-map','0:a:0','-map_metadata','1','-af',af,'-ar',str(sample_rate),'-ac','2','-c:a','pcm_s24le',str(tmp))
        actual=measure(tmp,lufs,tp,lra); info=probe(tmp); stream=next(s for s in info['streams'] if s['codec_type']=='audio')
        if (stream['codec_name'],int(stream['sample_rate']),stream['channels'],int(stream['bits_per_sample']))!=('pcm_s24le',sample_rate,2,24): raise RuntimeError('Output format mismatch')
        if abs(float(actual['input_i'])-lufs)>0.5 or float(actual['input_tp'])>tp+0.1:
            raise RuntimeError(f'Output outside target: {actual["input_i"]} LUFS, {actual["input_tp"]} dBTP; adjust target or source and review')
        if sha(source)!=before_hash: raise RuntimeError('Input changed; stop')
        report={'source_name':source.name,'source_sha256':before_hash,'original_metadata':original.get('format',{}).get('tags',{}),'original_stream_metadata':[s.get('tags',{}) for s in original['streams']],'working_mix_sha256':sha(audio_source),'output_sha256':sha(tmp),'output_format':{'codec':'pcm_s24le','sample_rate':sample_rate,'channels':2,'bits':24},'target':{'lufs':lufs,'true_peak_ceiling_dbtp':tp},'measured_output':{'lufs':float(actual['input_i']),'true_peak_dbtp':float(actual['input_tp'])},'note':'Derivative of identified original. Preserve the original and this record. Format conversion may not carry all embedded provenance; retain original records and disclose AI origin when applicable.'}
        # Exclusive writes: never overwrite preexisting artifacts.
        with destination.open('xb') as dst, tmp.open('rb') as src:
            import shutil; shutil.copyfileobj(src,dst)
        with manifest.open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2)
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('source',type=Path); p.add_argument('output',type=Path); p.add_argument('--lufs',type=float,default=-14); p.add_argument('--tp',type=float,default=-1); p.add_argument('--sample-rate',type=int,default=48000); p.add_argument('--authorized-working-mix',type=Path,default=None,help='Optional user-authorized derived mix; original remains the provenance reference'); a=p.parse_args(); print(json.dumps(master(a.source,a.output,a.lufs,a.tp,sample_rate=a.sample_rate,audio_source=a.authorized_working_mix),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
