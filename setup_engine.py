"""Opt-in CPU runtime and model provisioning; no administrator privileges."""
import hashlib, json, pathlib, urllib.request, zipfile, shutil, os, re
from core import ROOT, hardware, profile

def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Nexorium-Genesis'}),timeout=30) as r: return json.load(r)

def plan(mode='auto'):
    h=hardware(); cfg=profile(h,mode)
    if os.name!='nt': raise RuntimeError('Instalação automática disponível apenas no Windows.')
    import platform
    if platform.machine().lower() not in ('amd64','x86_64'): raise RuntimeError('Windows x64 necessário.')
    release=get_json('https://api.github.com/repos/ggml-org/llama.cpp/releases/latest')
    assets=[a for a in release['assets'] if re.search(r'bin-win-cpu-x64\.zip$',a['name'])]
    if not assets: raise RuntimeError('Runtime CPU x64 não encontrado na versão oficial.')
    a=assets[0]; size=cfg['size']; repo=f'Qwen/Qwen2.5-{size}-Instruct-GGUF'
    info=get_json(f'https://huggingface.co/api/models/{repo}?blobs=true')
    candidates=[s for s in info['siblings'] if s['rfilename'].lower().endswith('q4_k_m.gguf') and s.get('lfs',{}).get('sha256')]
    if len(candidates)!=1: raise RuntimeError('Modelo quantizado único com hash não encontrado.')
    m=candidates[0]; digest=a.get('digest') or ''
    if not digest.startswith('sha256:'): raise RuntimeError('Release sem SHA-256 publicado; instalação interrompida.')
    files=[dict(url=a['browser_download_url'],name=a['name'],size=a['size'],sha=digest.split(':')[1]),dict(url=f"https://huggingface.co/{repo}/resolve/{info['sha']}/{m['rfilename']}",name=m['rfilename'],size=m['lfs']['size'],sha=m['lfs']['sha256'])]
    if sum(f['size'] for f in files)*2+1024**3>h['disk']*2**30: raise RuntimeError('Espaço em disco insuficiente.')
    return files,cfg

def digest(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def download(f,folder,stop,progress):
    dest=folder/f['name']; part=dest.with_suffix(dest.suffix+'.part')
    if dest.exists() and digest(dest)==f['sha']: return dest
    offset=part.stat().st_size if part.exists() else 0
    if offset>f['size']: part.unlink();offset=0
    if offset!=f['size']:
        req=urllib.request.Request(f['url'],headers={'Range':f'bytes={offset}-'} if offset else {})
        with urllib.request.urlopen(req,timeout=30) as r:
            if r.status!=206: offset=0
            elif not r.headers.get('Content-Range','').startswith(f'bytes {offset}-'): raise RuntimeError('Resposta de retomada inválida.')
            with open(part,'ab' if offset else 'wb') as out:
                while True:
                    if stop.is_set(): raise InterruptedError('Cancelado; download parcial preservado.')
                    b=r.read(256*1024)
                    if not b: break
                    out.write(b);offset+=len(b);progress(f['name'],offset,f['size'])
                    if offset>f['size']: raise RuntimeError('Download excedeu tamanho previsto.')
    if part.stat().st_size!=f['size'] or digest(part)!=f['sha']:
        part.unlink();raise RuntimeError('Integridade do download inválida.')
    part.replace(dest);return dest

def extract_safe(path,target):
    with zipfile.ZipFile(path) as z:
        for item in z.infolist():
            p=(target/item.filename).resolve()
            if not p.is_relative_to(target.resolve()) or ':' in item.filename: raise RuntimeError('Caminho inválido no ZIP.')
        z.extractall(target)

def install(files,cfg,stop,progress):
    folder=ROOT/'downloads';folder.mkdir(parents=True,exist_ok=True)
    runtime,model=[download(f,folder,stop,progress) for f in files]
    if stop.is_set(): raise InterruptedError('Cancelado.')
    target=ROOT/'runtime'/files[0]['sha'][:16];target.mkdir(parents=True,exist_ok=True)
    extract_safe(runtime,target)
    exe=next(target.rglob('llama-server.exe'),None)
    if not exe: raise RuntimeError('Executável ausente no pacote oficial.')
    settings=dict(exe=str(exe),model=str(model),cfg=cfg)
    tmp=ROOT/'engine.tmp';tmp.write_text(json.dumps(settings),encoding='utf-8');tmp.replace(ROOT/'engine.json')
    return settings
