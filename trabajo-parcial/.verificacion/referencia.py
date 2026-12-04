import asyncio,sys,json
from pathlib import Path
exec(compile(Path(__file__).with_name('runner.py').read_text(encoding='utf-8-sig').rsplit("if __name__=='__main__'",1)[0], 'runner.py','exec'))
sys.path.insert(0,str(TEST))
from real import configurar
configurar()
async def aleatorio(browser,rep):
    ctx,page,j=await juego_nuevo(browser)
    try:
        fs=[]
        for k in range(2):
            val=await evaluar(j,{},100,10000+rep*2+k)
            fs.append(dict(replica=rep,partida=k,**val))
        return fs
    finally: await ctx.close()
async def referencia():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        g=await asyncio.gather(*(aleatorio(b,r) for r in range(5)))
        guardar('referencia-aleatoria.json',[f for rep in g for f in rep])
        await b.close()
asyncio.run(referencia())
