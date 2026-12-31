"""The last sheets: where the facts come from."""
import re
from page import *; from refs import S, REFS

HOST = lambda u: re.sub(r'^www\.', '', u.split('/')[2])
ROWS = lambda K: '<div class="refs">' + ''.join(f'<p id="s{S.used.index(k) + 1}"><b>{S.used.index(k) + 1}</b><span>{REFS[k][0]}. <a href="{REFS[k][1]}">{HOST(REFS[k][1])}</a></span></p>' for k in K) + '</div>'


def columns(K, y, rows):
    return ''.join(block(14 + i * 91, y, 87, ROWS(K[i * rows:(i + 1) * rows]), 'body small') for i in range(3) if K[i * rows:(i + 1) * rows])


PER = 26   # sources in one column


@sheet('Sources', None, 'Sources')
def sources():
    n = len(S.used); return '', head(f'The facts come from {n} sources, looked up in December 2026', 'Click a link to open it. Some were seen only as search results, so open the page before you rely on a number.', 236) + columns(S.used[:3 * PER], 35, PER)


@sheet('More sources, credits', None, 'Sources')
def sources_more():
    own = ['<p><b>Drawings and numbers</b> of both helmets come from the 3D models of this project, slicer runs and checks. Nothing has been printed or bought yet.</p>', '<p><b>The face</b> is based on “Devtac Ronin Respirator Helmet” by Just/SDA (<a href="https://sketchfab.com/j87872776">sketchfab.com/j87872776</a>), licence CC BY 4.0, changed.</p>', '<p><b>The font</b> is D-DIN-PRO, SIL Open Font License. <b>XREAL, ROOF, Topdon</b> and the other names belong to their owners. This book has no connection with them.</p>']
    K = S.used[3 * PER:]; per = -(-len(K) // 3); y = 29 + per * 6.3 + 6; return '', head('More sources, and who made what', '', 236) + columns(K, 29, per) + block(14, y, 269, '<h2>Helmets, face, font, names</h2>') + ''.join(block(14 + i * 91, y + 7, 87, t) for i, t in enumerate(own))
