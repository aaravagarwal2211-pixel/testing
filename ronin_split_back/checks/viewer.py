"""Puts the moving model into a page: ../model/helmet_3d.html, one file that works without internet.   python3 viewer.py small.glb [folder]
small.glb: from model.py.  folder: also writes the page for the web there (index.html and helmet.glb next to it).  Needs node with esbuild and three 0.170 (NODE_PATH = their node_modules)."""
import base64, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, 'viewer'); page = open(os.path.join(SRC, 'page.html')).read(); js = open(os.path.join(SRC, 'viewer.js')).read().replace('SIZE', str(os.path.getsize(sys.argv[1]))); N = os.environ['NODE_PATH']; VERSION = '0.170.0'
code = subprocess.run([os.path.join(N, '.bin', 'esbuild'), '--bundle', '--minify', '--format=iife', '--loader=js', '--legal-comments=inline'], input=js, capture_output=True, text=True, check=True, cwd=SRC, env=dict(os.environ, NODE_PATH=N)).stdout.replace('</script', '<\\/script')
out = os.path.join(os.path.dirname(HERE), 'model', 'helmet_3d.html'); open(out, 'w').write(page.replace('<!--SCRIPT-->', '<script type="text/plain" id="model">%s</script>\n<script>%s</script>' % (base64.b64encode(open(sys.argv[1], 'rb').read()).decode(), code))); print(out, '%.1f MB' % (os.path.getsize(out) / 1e6))
if len(sys.argv) > 2:
    os.makedirs(sys.argv[2], exist_ok=True); cdn = 'https://cdn.jsdelivr.net/npm/three@%s/' % VERSION; links = '<script type="importmap">{"imports":{"three":"%sbuild/three.module.min.js","three/addons/":"%sexamples/jsm/"}}</script>\n<script type="module">\n%s</script>' % (cdn, cdn, js)
    open(os.path.join(sys.argv[2], 'index.html'), 'w').write(page.replace('<!--SCRIPT-->', links)); shutil.copy(sys.argv[1], os.path.join(sys.argv[2], 'helmet.glb'))
