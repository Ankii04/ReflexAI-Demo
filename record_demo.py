"""Optional, requires playwright and local Chrome. Records only the local demo tab."""
import asyncio, base64, time
from pathlib import Path
from playwright.async_api import async_playwright

async def demo():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel="chrome",headless=True)
        context=await b.new_context(viewport=dict(width=1360,height=900))
        sink=await context.new_page()
        page=await context.new_page()
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        await page.goto("http://127.0.0.1:8765/")
        await page.wait_for_function("!document.querySelector('#run').disabled",timeout=9000)
        await page.wait_for_timeout(500)
        await page.screenshot(path="private/lab.png")
        assert await page.locator("#live").input_value()=="offline"
        ext=await sink.evaluate("""()=>{
            const c=document.createElement('canvas'); c.width=1360;c.height=900;
            const g=c.getContext('2d'),parts=[];
            const type=MediaRecorder.isTypeSupported('video/mp4;codecs=avc1.42001f')?'video/mp4;codecs=avc1.42001f':'video/webm;codecs=vp8';
            const rec=new MediaRecorder(c.captureStream(15),{mimeType:type,videoBitsPerSecond:3000000});
            rec.ondataavailable=e=>parts.push(e.data);
            window.push=async url=>{let i=new Image();i.src=url;await i.decode();g.drawImage(i,0,0)};
            window.finish=()=>new Promise(resolve=>{rec.onstop=()=>{let f=new FileReader();f.onload=()=>resolve(f.result);f.readAsDataURL(new Blob(parts))};rec.stop()});
            rec.start();return type.startsWith('video/mp4')?'mp4':'webm';
        }""")
        async def capture(seconds):
            until=time.monotonic()+seconds
            while time.monotonic()<until:
                data=await page.screenshot(type="jpeg",quality=90)
                await sink.evaluate("data=>push(data)","data:image/jpeg;base64,"+base64.b64encode(data).decode())
                await asyncio.sleep(.04)
        await capture(1.8)
        for mode,scene in [("sequential","move"),("full","move"),("full","interrupt"),("full","recovery")]:
            await page.select_option("#mode",mode)
            await page.select_option("#scenario",scene)
            await capture(1.1)
            await page.click("#run")
            await capture(3.4)
            state=await page.evaluate("async()=>await (await fetch('/api/state')).json()")
            print(mode,scene,state["result"],flush=True)
            assert state["result"]["success"]
            if scene=="interrupt":
                await page.click('nav a[href="#trace"]')
                await capture(2.8)
                await page.click('nav a[href="#lab"]')
        await page.click('nav a[href="#trace"]')
        await capture(3.4)
        await page.screenshot(path="private/trace.png")
        await page.click('nav a[href="#bench"]')
        await page.select_option("#case","move")
        await capture(4.1)
        await page.screenshot(path="private/perf.png")
        raw=await sink.evaluate("finish()")
        Path("ReflexAI_Offline_Demo."+ext).write_bytes(base64.b64decode(raw.split(",")[1]))
        print(ext,errors)
        assert not errors
        await b.close()

if __name__=="__main__":
    asyncio.run(demo())
