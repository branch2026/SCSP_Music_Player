"""On-demand CRI bank decoding via vgmstream. No network or game directory writes.
JSON metadata convention follows SCSP-Resource-Downloader v0.1.6 scsp_audio_export.py.
Keep ACB-first semantics; AWB is fallback for default track only, not an
assertion that ACB cue ordinals equal AWB wave ordinals.
"""
import argparse, json, subprocess, sys, wave
from pathlib import Path
from scsp_download import write_json


def cli(decoder, args):
    return subprocess.run([str(decoder), *map(str, args)], capture_output=True,
                          encoding='utf-8', errors='replace', timeout=300,
                          cwd=str(Path(decoder).parent),
                          creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))


def metadata(result):
    if result.returncode: raise ValueError('metadata exit '+str(result.returncode))
    data = json.loads(result.stdout.lstrip('\ufeff'))
    info = data.get('streamInfo') or {}
    total = info.get('total', 1) or 1
    if type(total) is not int or not 1 <= total <= 10000:
        raise ValueError('invalid track count')
    return dict(total=total, name=info.get('name'), sample_rate=data.get('sampleRate'),
                samples=data.get('numberOfSamples'))


def verify_wav(path):
    # Default vgmstream CLI output is PCM; verify usable audio, not just a header.
    with wave.open(str(path), 'rb') as w:
        frames, channels, width, rate = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        if min(frames, channels, width, rate) <= 0 or not w.readframes(1):
            raise ValueError('empty WAV')
        if frames * channels * width > path.stat().st_size - 44:
            raise ValueError('truncated WAV')
        return dict(frames=frames, channels=channels, sample_rate=rate)


def decode(decoder, source, subsong, out, report_path, run=cli, *, allow_fallback=True, require_metadata=False):
    decoder, source, out, report_path = map(lambda p: Path(p).resolve(), (decoder, source, out, report_path))
    if source.suffix.lower() not in ('.acb', '.awb') or not source.is_file():
        raise ValueError('invalid prepared bank')
    if not decoder.is_file() or type(subsong) is not int or not 1 <= subsong <= 10000:
        raise ValueError('invalid decoder or subsong')
    if out.exists() or out == source or out.suffix.lower() != '.wav':
        raise ValueError('invalid output')
    out.parent.mkdir(parents=True, exist_ok=True)
    temp = out.with_suffix('.part.wav')
    if temp.exists(): raise ValueError('temporary file already exists')
    choices = [source]
    side = source.with_suffix('.awb')
    if allow_fallback and source.suffix.lower() == '.acb' and subsong == 1 and side.is_file():
        choices.append(side)
    report = dict(schema=1, decoder=decoder.name, bank=source.name, requested_subsong=subsong,
                  attempts=[], selected=None, result='failed')
    try:
        for bank in choices:
            attempt = dict(bank=bank.name, metadata=None)
            report['attempts'].append(attempt)
            # Probe is diagnostic. A metadata failure alone must not regress old working audio.
            p = None
            try:
                p = run(decoder, ['-m', '-I', '-s', str(subsong), bank])
                attempt['metadata'] = metadata(p)
            except (ValueError, TypeError, AttributeError, OSError, subprocess.TimeoutExpired) as e:
                attempt['metadata_error'] = str(e)
                if p is not None:
                    attempt['metadata_log'] = (p.stdout+'\n'+p.stderr)[-4000:]
            try:
                if require_metadata and (attempt['metadata'] is None or subsong > attempt['metadata']['total']):
                    raise ValueError('指定音轨元数据不可验证或编号超界')
                p = run(decoder, ['-i', '-s', str(subsong), '-o', temp, bank])
                attempt['decode_exit'] = p.returncode
                attempt['decode_log'] = (p.stdout+'\n'+p.stderr)[-4000:]
                if p.returncode != 0: raise ValueError('decode exit '+str(p.returncode))
                attempt['wav'] = verify_wav(temp)
                # Output path is owned by this unique preparation directory.
                temp.rename(out)
                report.update(selected=bank.name, result='ok', fallback=bank != source,
                              track_count=(attempt['metadata'] or {}).get('total'))
                return out
            except (ValueError, OSError, EOFError, wave.Error, subprocess.TimeoutExpired) as e:
                attempt['decode_error'] = str(e)
            finally:
                temp.unlink(missing_ok=True)
        raise ValueError('解码失败：\n'+'\n'.join(a['bank']+': '+a.get('decode_error','')+'\n'+a.get('decode_log','') for a in report['attempts']))
    finally:
        write_json(report_path, report)


def main():
    p = argparse.ArgumentParser()
    for key in ('decoder','input','out','report'): p.add_argument('--'+key, type=Path, required=True)
    p.add_argument('--subsong', type=int, default=1)
    p.add_argument('--exact-bank', action='store_true')
    a = p.parse_args()
    try: print(decode(a.decoder,a.input,a.subsong,a.out,a.report,allow_fallback=not a.exact_bank,require_metadata=a.exact_bank))
    except Exception as e: print(str(e),file=sys.stderr);sys.exit(1)

if __name__ == '__main__': main()
