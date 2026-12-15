"""Build self-contained browser fallback from the same frontend sources."""
from pathlib import Path
import base64
root=Path(__file__).resolve().parent
p=root/'frontend'; s=(p/'index.html').read_text(encoding='utf-8')
s=s.replace('<link rel="stylesheet" href="./style.css">','<style>'+ (p/'style.css').read_text(encoding='utf-8')+'</style>')
s=s.replace('<link rel="icon" href="./icon.svg" type="image/svg+xml">','')
s=s.replace('<script src="./vendor/react.js"></script>','<script>window.LKD_DEMO=true;</script><script>'+ (p/'vendor/react.js').read_text(encoding='utf-8')+'</script>')
for file in ['vendor/react-dom.js','seed.js','src/discovery.js','src/app.js']:
    js=(p/file).read_text(encoding='utf-8')
    if file=='src/app.js': js=js.replace('./icon.svg','data:image/svg+xml;base64,'+base64.b64encode((p/'icon.svg').read_bytes()).decode())
    s=s.replace(f'<script src="./{file}"></script>','<script>'+js+'</script>')
s=s.replace('</head>', '<!--\n'+(p/'vendor/LICENSE.txt').read_text(encoding='utf-8')+'\n--></head>')
(root/'OPEN-DEMO.html').write_text(s,encoding='utf-8')
