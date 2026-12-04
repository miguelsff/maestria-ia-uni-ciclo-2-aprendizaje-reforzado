import os,sys,json,time,re,tempfile,base64,io
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
os.chdir(ROOT/'entregable')
base=Path(r'C:\Users\USER\AppData\Local\uv\cache')
packages='playwright greenlet pyee matplotlib numpy pillow cycler packaging contourpy pyparsing fonttools python-dateutil tzdata six kiwisolver ipykernel ipython ipython-pygments-lexers stack-data executing asttokens pure-eval decorator matplotlib-inline traitlets prompt-toolkit wcwidth pygments jedi parso colorama typing-extensions nest-asyncio tornado jupyter-client jupyter-core psutil pyzmq platformdirs comm debugpy pip nbformat jsonschema jsonschema-specifications referencing rpds-py attrs fastjsonschema pywin32 pywinpty pywin32-ctypes pyyaml'.split()
paths=[]
for pkg in packages:
    d=base/'wheels-v6'/'pypi'/pkg
    cs=[f for f in d.glob('*') if re.search(r'-(?:py[23](?:\.py3)?|cp312|cp3(?:[7-9]|10|11)(?=-abi3))-.*(?:any|win_amd64)$',f.name) and f.is_file()]
    if cs:
        f=max(cs,key=lambda p:tuple(map(int,re.findall('[0-9]+',p.name.split('-')[0]))))
        paths.append(str(base/f.read_text().strip()))
sys.path[:0]=paths+[str(ROOT/'.pacman-testing')]
td=tempfile.mkdtemp()
os.environ.update(PYTHONPATH=os.pathsep.join(paths),PYTHONDONTWRITEBYTECODE='1',PIP_NO_INDEX='1',PIP_DISABLE_PIP_VERSION_CHECK='1',PIP_NO_CACHE_DIR='1',PIP_PREFIX=td,PLAYWRIGHT_SKIP_BROWSER_GC='1',IPYTHONDIR=td,MPLCONFIGDIR=td,JUPYTER_CONFIG_DIR=td,JUPYTER_RUNTIME_DIR=td,MPLBACKEND='module://matplotlib_inline.backend_inline')
from real import configurar
configurar()
os.environ['PLAYWRIGHT_BROWSERS_PATH']=str(HERE/'browsers')
import nbformat, IPython, matplotlib
from IPython.terminal.interactiveshell import TerminalInteractiveShell
from IPython.utils.capture import capture_output


n=nbformat.read('laberinto_rl.ipynb',as_version=4)
nbformat.validate(n)
shell=TerminalInteractiveShell.instance(simple_prompt=True)
shell.display_formatter.active_types=['text/plain','text/markdown','image/png']
for fmt in shell.display_formatter.active_types:shell.display_formatter.formatters[fmt].enabled=True
shell.run_line_magic('matplotlib','inline')
idx=0
for c in n.cells:
    if c.cell_type!='code':continue
    idx+=1
    c.outputs=[];c.execution_count=idx
    print('INICIA',idx,c.id,time.strftime('%H:%M:%S'),flush=True)
    with capture_output() as cap:
        r=shell.run_cell(c.source,store_history=False)
    for tag,txt in [('stdout',cap.stdout),('stderr',cap.stderr)]:
        if txt:c.outputs.append(nbformat.v4.new_output('stream',name=tag,text=txt))
    for out in cap.outputs:
        data={}
        for k,v in out.data.items():
            data[k]=base64.b64encode(v).decode() if isinstance(v,bytes) else v
        c.outputs.append(nbformat.v4.new_output('display_data',data=data,metadata=out.metadata or {}))
    if c.id=='instalar' and (shell.user_ns.get('_exit_code',0) or 'ERROR:' in cap.stdout+cap.stderr): raise RuntimeError(cap.stdout+cap.stderr)
    r.raise_error()
    print('OK',c.id,str(cap.stdout)[:220],len(cap.outputs),flush=True)
    if c.id=='experimentos':
        u=shell.user_ns
        vals={'curvas':[[list(k),h] for k,h in u['curvas'].items()],'filas':u['filas'],'q_demo':list(u['q_demo'].items()),'referencia':u['referencia']}
        (HERE/'segundo-estudio.json').write_text(json.dumps(vals),encoding='utf8')
    if c.id=='partida':
        u=shell.user_ns
        (HERE/'segunda-demo.json').write_text(json.dumps({'partida':u['partida'],'giros':u['giros'],'fotos':[x[:4] for x in u['fotos']]}),encoding='utf8')
        for i,(*_,f) in enumerate(u['fotos']): (HERE/f'segunda-demo-{i}.png').write_bytes(f)
    nbformat.write(n,HERE/'ejecutado.ipynb')
nbformat.validate(n)
print('TERMINADO',idx,flush=True)