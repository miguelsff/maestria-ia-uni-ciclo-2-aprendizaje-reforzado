import os,sys,json,asyncio,hashlib,re,ast
from pathlib import Path
tmp=Path(__file__).resolve().parent
sys.path.insert(0,str(tmp.parent/'.pacman-testing'))
from real import configurar
configurar()
os.chdir(tmp.parent/'entregable')
nb=json.loads(Path('laberinto_rl.ipynb').read_bytes())
for c in nb['cells']:
    src=''.join(c['source'])
    if c['cell_type']=='markdown':
        for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',src):
            if not re.match('https?://',link): assert Path(link).exists(),link
    elif c['id']!='instalar':
        compile(src,c['id'],'exec',flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
        if c['id'] in ('pixeles','navegador','control','politica'): exec(src,globals())
assert len(q_demo) and Path('pacman/index.html')==ruta_juego
t={'s':[2,0,0,0],'u':[4,1,99,0]}
actualizar(t,'Q-learning','s',0,10,'u',1,False,(0,1))
assert abs(t['s'][0]-4.36)<1e-12
x=Observacion((),None,9980,1,2,False,()); y=Observacion((),None,10010,1,2,False,())
assert vidas_perdidas(x,y)==1
async def probar():
    async with navegador() as b, abrir_juego(b) as juego:
        r=await evaluar(juego,q_demo,16,514)
        print('Prueba con las celdas finales y la política incluida:',r)
        assert r['puntaje']>=0 and r['nivel']>=1 and r['pasos']>0
asyncio.run(probar())
print('Comprobaciones superadas.')
