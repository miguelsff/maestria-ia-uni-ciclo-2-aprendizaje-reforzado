import asyncio, json, os, sys, time, statistics as st
from pathlib import Path
from random import Random
from itertools import product
from playwright.async_api import async_playwright
PROY=Path(__file__).resolve().parents[1]
TEST=PROY/'.pacman-testing'
OUT=PROY/'.verificacion'
os.chdir(PROY/'entregable')
for script in ('vision.tmp.py','browser.tmp.py','rl.tmp.py'):
    exec(compile((PROY/script).read_text(encoding='utf-8-sig'),script,'exec'),globals())

def guardar(nombre, objeto):
    out=OUT/nombre
    temporal=out.with_suffix('.part')
    temporal.write_text(json.dumps(objeto,ensure_ascii=False),encoding='utf-8')
    temporal.replace(out)

async def juego_nuevo(browser):
    page=await browser.new_page(viewport={'width':700,'height':760},device_scale_factor=1)
    await page.goto(ruta_juego.resolve(strict=True).as_uri(),wait_until='domcontentloaded')
    await page.wait_for_function("""() => {const c=document.querySelector('#pacman canvas');if (!c) return false;return c.getContext('2d').getImageData(0,c.height-30,30,30).data.some((v,i)=>i%4!==3 && v>60)}""",timeout=60000)
    await preparar_vision(page)
    return page.context,page,Juego(page,.15)

async def piloto(b):
    ctx,page,j=await juego_nuevo(b)
    rd=Random(666)
    obs=await j.iniciar()
    datos=[]; coords=[]
    for i in range(50):
        inicio=time.perf_counter()
        antes=obs
        a=elegir({},obs.estado,0,rd,obs.acciones)
        obs=await j.paso(a)
        datos.append(time.perf_counter()-inicio)
        coords.append([i,a,obs.posicion,obs.puntaje,obs.vidas])
        if obs.terminado: break
    t=st.median(datos)
    informe=dict(n=len(datos),segundos=sum(datos),mediana_paso_s=t,decisiones_s=len(datos)/sum(datos),puntaje=obs.puntaje,
        vidas=obs.vidas,nivel=obs.nivel,terminado=obs.terminado,observaciones=coords,
        presupuesto_train=max(160,min(400,round(24/t))),presupuesto_eval=max(100,min(220,round(15/t))),
        replicas=5,partidas_eval=2,contextos_simultaneos=8)
    guardar('piloto.json',informe)
    await ctx.close()
    return informe

async def verificar_numero(b, sem, rep, algo, eps, penal, pilot):
    await sem.acquire()
    archivo=f"corrida-{rep}-{algo}-{eps}-{penal}.json"
    try:
        if (OUT/archivo).is_file(): return
        ctx,page,j=await juego_nuevo(b)
        try:
            inicio=time.perf_counter()
            q,h=await entrenar(j,algo,pilot['presupuesto_train'],1000+rep,eps,penal)
            curva_s=time.perf_counter()-inicio
            filas=[]
            for k in range(pilot['partidas_eval']):
                f=await evaluar(j,q,pilot['presupuesto_eval'],10000+rep*pilot['partidas_eval']+k)
                filas.append(dict(algoritmo=algo,eps_final=eps,penalidad=penal,replica=rep,partida=k,**f))
            ob=dict(algoritmo=algo,eps_final=eps,penalidad=penal,replica=rep,historial=h,filas=filas,segundos_entrenando=curva_s,estados_learned=len(q))
            if (algo,eps,penal,rep)==('Q-learning',0.05,0,0):ob['q_demo']=list(q.items())
            guardar(archivo,ob)
            print('LISTA',archivo,'train',round(curva_s,2),'eval', [x['puntaje'] for x in filas],flush=True)
        finally: await ctx.close()
    finally:sem.release()

async def demo_visible(pw):
    b=await pw.chromium.launch(headless=False,channel="chrome")
    try:
        ctx,page,j=await juego_nuevo(b)
        ob=json.loads((OUT/'corrida-0-Q-learning-0.05-0.json').read_text(encoding='utf-8'))
        q={tuple(s):v for s,v in ob['q_demo']}
        anim=[]; muestras=[]; poshist=[]; giros=0; ultima=None
        from base64 import b64decode
        async def paso(i,a,antes,despues):
            nonlocal giros,ultima
            mov=None
            if antes.posicion is not None and despues.posicion is not None:
                dy=despues.posicion[0]-antes.posicion[0]; dx=despues.posicion[1]-antes.posicion[1]
                if abs(dy)<=2 and abs(dx)<=2 and (abs(dy)>0)!=(abs(dx)>0):
                    mov=(int(dy>0)-int(dy<0),int(dx>0)-int(dx<0))
            gira=(
                mov is not None and ultima is not None and
                ((mov[0]!=0)!=(ultima[0]!=0)) and
                antes.vidas==despues.vidas
            )
            if mov is not None: ultima=mov
            if gira: giros+=1
            muestrear=len(muestras)<8 and (i==1 or (gira and giros in [1,2,4,8]) or antes.vidas!=despues.vidas or despues.terminado)
            if muestrear:
                archivo=f'demo-{i:04}.png'
                url=await page.locator('canvas').first.evaluate("c => c.toDataURL('image/png')")
                (OUT/archivo).write_bytes(b64decode(url.split(',')[1]))
                muestras.append(dict(paso=i,foto=archivo,accion=a,antes=antes.posicion,posicion=despues.posicion,puntaje=despues.puntaje,vidas=despues.vidas,giro=gira))
            anim.append(dict(paso=i,accion=a,posicion=despues.posicion,puntaje=despues.puntaje,vidas=despues.vidas,nivel=despues.nivel,giro=gira))
        f=await evaluar(j,q,1200,4931,al_paso=paso)
        guardar('demo.json',dict(resultado=f,giros=giros,muestras=muestras,trayectoria=anim))
        print('DEMO',f,'giros',giros,flush=True)
    finally: await b.close()

async def main():
    async with async_playwright() as pw:
        if '--demo' in sys.argv:
            return await demo_visible(pw)
        b=await pw.chromium.launch(headless=True)
        p=(json.loads((OUT/'piloto.json').read_text(encoding='utf-8')) if (OUT/'piloto.json').is_file() else await piloto(b))
        print('PILOTO', {k:v for k,v in p.items() if k!='observaciones'},flush=True)
        if '--piloto' not in sys.argv:
            sem=asyncio.Semaphore(p['contextos_simultaneos'])
            tareas=[verificar_numero(b,sem,r,a,e,h,p) for r in range(p['replicas']) for a in ['Q-learning','SARSA'] for e,h in [(0.05,0),(0.01,0),(0.20,0),(0.05,50)]]
            await asyncio.gather(*tareas)
            corridas=[json.loads(f.read_text(encoding='utf-8')) for f in sorted(OUT.glob('corrida-*.json'))]
            guardar('resultados.json',dict(piloto=p,corridas=corridas))
        await b.close()
if __name__=='__main__':
    sys.path.insert(0,str(TEST))
    from real import configurar
    configurar();asyncio.run(main())

