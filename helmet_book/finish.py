"""Makes the finished book:  python3 finish.py   ->  Novum_Bellator_drawing_book.pdf

Builds all sheets (book.py), stores every picture with its own small list of colours instead of three bytes per dot (nothing is lost), adds bookmarks by part, and checks the result."""
import os, subprocess, sys, warnings, zlib
import numpy as np
warnings.filterwarnings('ignore'); import pymupdf
import book, page as P
OUT = os.path.join(P.HERE, 'Novum_Bellator_drawing_book.pdf')


def smaller(d):
    """pictures with at most 256 colours: one byte per dot and a list of colours"""
    done = set(); before = after = 0
    for p in d:
        for x, _, w, h, bits, *_ in p.get_images(full=True):
            if x in done: continue
            done.add(x); raw = d.xref_stream(x); old = len(d.xref_stream_raw(x)); before += old; after += old; base = d.xref_get_key(x, 'ColorSpace')[1]
            if bits != 8 or len(raw) != w * h * 3: continue
            a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.uint32); c, i = np.unique(a[:, 0] << 16 | a[:, 1] << 8 | a[:, 2], return_inverse=True)
            if len(c) > 256: continue
            i = i.reshape(h, w).astype(np.uint8); k = 8
            if len(c) <= 16: i = np.pad(i, ((0, 0), (0, w % 2))); i, k = (i[:, ::2] << 4 | i[:, 1::2]), 4
            new = zlib.compress(i.tobytes(), 9)
            if len(new) < old: d.update_stream(x, new, new=False, compress=False); d.xref_set_key(x, 'Filter', '/FlateDecode'); d.xref_set_key(x, 'DecodeParms', 'null'); d.xref_set_key(x, 'BitsPerComponent', str(k)); d.xref_set_key(x, 'ColorSpace', '[/Indexed %s %d <%s>]' % (base, len(c) - 1, ''.join('%06x' % v for v in c))); after += len(new) - old
    return len(done), before / 1e6, after / 1e6


if __name__ == '__main__':
    subprocess.run([sys.executable, os.path.join(P.HERE, 'book.py')], check=True); d = pymupdf.open(os.path.join(P.CACHE, 'raw.pdf')); n = len(P.SHEETS); assert len(d) == n, (len(d), n)
    print('%d pictures, %.1f MB before, %.1f MB now' % smaller(d)); toc, part = [], None
    for i, s in enumerate(P.SHEETS, 1):
        q = s['part'] or 'Start'
        if q != part: toc.append([1, q, i]); part = q
        toc.append([2, s['title'], i])
    d.set_toc(toc, collapse=2); d.set_metadata(dict(title='Novum Bellator: drawing book', subject='Drawings, spec list and way forward for the old helmet with the servo face and the new helmet with the split back', keywords='', author='', creator='', producer='', creationDate=d.metadata['creationDate'], modDate=d.metadata['modDate']))
    c = d.pdf_catalog(); d.xref_set_key(c, 'PageMode', '/UseOutlines'); d.xref_set_key(c, 'PageLayout', '/SinglePage'); d.save(OUT, garbage=4, deflate=True)
    d = pymupdf.open(OUT); T = ''.join(p.get_text() for p in d); bad = [i for i, p in enumerate(d, 1) if abs(p.rect.width - 841.9) > 1.5 or abs(p.rect.height - 595.3) > 1.5]; open_ = {f[3] for p in d for f in p.get_fonts() if f[1] == 'n/a' and f[2] != 'Type3'}; L = [l for p in d for l in p.get_links()]
    print('%s: %d pages, %.1f MB, %d bookmarks, %d links on the web, %d inside; pages of another size: %s; fonts not inside: %s; open page numbers: %d' % (os.path.basename(OUT), len(d), os.path.getsize(OUT) / 1e6, len(d.get_toc()), sum(l['kind'] == 2 for l in L), sum(l['kind'] != 2 for l in L), bad or 'none', open_ or 'none', T.count('sheet ?'))); assert not bad and not open_ and 'sheet ?' not in T
