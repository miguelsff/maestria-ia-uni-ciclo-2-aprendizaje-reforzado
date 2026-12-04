from pathlib import Path
exec(compile(Path(__file__).with_name('runner.py').read_text(encoding='utf-8-sig').rsplit("if __name__=='__main__'",1)[0],'runner.py','exec'))
sys.path.insert(0,str(TEST))
from real import configurar
configurar()
async def continuidad(b,k):
    ctx,pg,j=await juego_nuevo(b)
    try:
        ob=json.loads((OUT/'corrida-0-Q-learning-0.05-0.json').read_text(encoding='utf-8'))
        q={tuple(s):v for s,v in ob['q_demo']}
        cambios=[]
        async def cap(i,a,p,s):
            if p.nivel!=s.nivel:
                await pg.locator('canvas').first.screenshot(path=OUT/f'nivel-{k}-{s.nivel}.png')
                cambios.append(dict(decision=i,anterior=p.nivel,siguiente=s.nivel,puntos=s.puntaje,vidas=s.vidas))
        row=await evaluar(j,q,900,28000+k,al_paso=cap)
        return dict(partida=k,cambios=cambios,**row)
    finally:await ctx.close()
async def run():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        filas=await asyncio.gather(*(continuidad(b,k) for k in range(3)))
        guardar('continuidad.json',filas)
        print(filas,flush=True)
        await b.close()
asyncio.run(run())
