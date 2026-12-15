from pathlib import Path
import base64,os
h=Path('viewer.html').read_text().replace('@@js@@',Path('app.bundle.js').read_text().replace('</script>','<\\/script>')).replace('@@data@@',Path('data.json').read_text()).replace('@@img@@',base64.b64encode(Path('v1.png').read_bytes()).decode())
Path(os.environ['OUT'],'三楼互动模型.html').write_text(h)
