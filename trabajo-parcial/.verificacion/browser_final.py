import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from playwright.async_api import async_playwright

ruta_juego = Path("pacman/index.html")
TECLAS = ("ArrowUp", "ArrowRight", "ArrowDown", "ArrowLeft")


class Juego:
    def __init__(self, pagina, intervalo):
        self.pagina = pagina
        self.intervalo = intervalo

    async def leer_activa(self):
        # Las cuentas atrás y el cambio de vida son parte del juego.
        async with asyncio.timeout(18):
            while True:
                obs = await observar(self.pagina)
                if obs.terminado or (obs.posicion is not None and obs.acciones):
                    return obs
                await asyncio.sleep(0.1)

    async def iniciar(self):
        await self.pagina.keyboard.press("n")
        await asyncio.sleep(0.1)
        return await self.leer_activa()

    async def paso(self, accion):
        await self.pagina.keyboard.press(TECLAS[accion])
        await asyncio.sleep(self.intervalo)
        return await self.leer_activa()


@asynccontextmanager
async def navegador(visible=False):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=not visible, channel="chrome" if visible else None)
        try:
            yield b
        finally:
            await b.close()

@asynccontextmanager
async def abrir_juego(b):
    pagina = await b.new_page()
    try:
        await pagina.goto(ruta_juego.resolve(strict=True).as_uri(), wait_until="domcontentloaded")
        # El pie se dibuja tras cargar los audios y activar el teclado.
        await pagina.wait_for_function("""() => {
            const c = document.querySelector('#pacman canvas');
            if (!c) return false;
            const rgba = c.getContext('2d').getImageData(0,c.height-30,30,30).data;
            return rgba.some((v,i) => i%4 !== 3 && v > 60);
        }""", timeout=60000)
        await preparar_vision(pagina)
        yield Juego(pagina, 0.15)
    finally:
        await pagina.close()
