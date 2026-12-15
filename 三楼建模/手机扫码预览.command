#!/bin/zsh
# 双击启动，关闭终端或按 Control+C 停止。只读这份 HTML，不共享所在文件夹。
set -eu
ENV_PY="$HOME/code/office-design-3f-env/venv/bin/python"
if [[ ! -x "$ENV_PY" ]]; then
  print '这台电脑上没有三楼建模环境，请直接用浏览器打开《三楼第一人称漫游.html》。'
  exit 1
fi
exec "$ENV_PY" - "$0" "$@" <<'PY'
import ipaddress, os, secrets, subprocess, sys, tempfile, threading, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from reportlab.graphics.barcode.qrencoder import QRCode, QRErrorCorrectLevel

test='--self-test' in sys.argv[2:]
page=Path(sys.argv[1]).resolve().with_name('三楼第一人称漫游.html')
if not page.is_file():
    page=Path.home()/'code/office-design-3f/三楼建模/三楼第一人称漫游.html'
data=page.read_bytes()
def local_address():
    networks=[ipaddress.ip_network(n) for n in ('192.168.0.0/16','10.0.0.0/8','172.16.0.0/12')]
    for dev in ('en0','en1','en2','en3','en4','en5','en6'):
        out=subprocess.run(['/usr/sbin/ipconfig','getifaddr',dev],capture_output=True,text=True).stdout.strip()
        if out and any(ipaddress.ip_address(out) in n for n in networks):
            return out
    raise SystemExit('当前没有可用的局域网地址。请把电脑和手机接入同一个 Wi-Fi。')
ip='127.0.0.1' if test else local_address()
url_path='/'+secrets.token_urlsafe(18)+'/'
class OnlyTour(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if self.path!=url_path or self.headers.get('Host')!=host:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        try:self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError):pass

with ThreadingHTTPServer((ip,0),OnlyTour) as server, tempfile.TemporaryDirectory() as temp:
    host=ip+':'+str(server.server_port)
    url='http://'+host+url_path
    qr=QRCode(4,QRErrorCorrectLevel.M)
    qr.addData(url)
    qr.make()
    n=qr.getModuleCount()
    modules=''.join(f'M{x+4} {y+4}h1v1h-1z' for y in range(n) for x in range(n) if qr.isDark(y,x))
    view=Path(temp)/'手机扫码预览.html'
    view.write_text(f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>三楼漫游 · 手机扫码</title>
    <style>body{{margin:0;min-height:100vh;display:grid;place-content:center;text-align:center;background:#f3f3ed;color:#173d35;font:16px -apple-system,"PingFang SC",sans-serif}}h1{{font-size:24px}}svg{{margin:10px auto;background:white}}p{{line-height:1.7}}small{{color:#607469}}a{{color:#164d43}}</style>
    <h1>3F　手机扫码漫游</h1><p>手机和电脑连入同一 Wi-Fi，再用手机相机扫码。<br>进入后点地面行走，拖动画面转向。</p>
    <svg width="328" height="328" viewBox="0 0 {n+8} {n+8}" shape-rendering="crispEdges"><path d="{modules}"/></svg>
    <p><a href="{url}">在本机打开漫游</a></p><small>仅在可信局域网使用。保留终端窗口，30 分钟后自动关闭。<br>按 Control + C 可提前结束，重新启动后二维码会更新。</small></html>''')
    if test:
        import urllib.request, urllib.error
        threading.Thread(target=server.serve_forever,daemon=True).start()
        direct=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        assert direct.open(url,timeout=3).read()==data
        try:direct.open('http://'+host+'/',timeout=3)
        except urllib.error.HTTPError as exc:assert exc.code==404
        else:raise AssertionError('不应显示目录')
        server.shutdown()
        print('已在本机验证预览网页与目录隔离。')
    else:
        print('手机与电脑连接同一 Wi-Fi 后，可在手机浏览器打开',url,flush=True)
        print('仅在可信网络中使用。30 分钟后自动停止，按 Control + C 可提前结束。',flush=True)
        subprocess.run(['/usr/bin/open',str(view)])
        server.timeout=.75
        until=time.monotonic()+1800
        try:
            while time.monotonic()<until:server.handle_request()
        except KeyboardInterrupt:pass
PY
