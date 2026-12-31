"""Builds the drawing book.   python3 book.py [sheet names]    ->  cache/raw.pdf (with names: cache/part.pdf).   The finished PDF comes from finish.py"""
import os, subprocess, sys, time
import page as P
import sheets_start, sheets_old
for more in ('sheets_new', 'sheets_numbers', 'sheets_next', 'sheets_plan', 'sheets_end'):
    if os.path.exists(os.path.join(P.HERE, more + '.py')): __import__(more)

if __name__ == '__main__':
    only = sys.argv[1:]; t = time.time(); h = os.path.join(P.CACHE, 'part.html' if only else 'book.html'); n = P.build(h, only); out = os.path.join(P.CACHE, 'part.pdf' if only else 'raw.pdf'); print('%d sheets, page made in %.0f s' % (n, time.time() - t)); t = time.time()
    subprocess.run(['node', os.path.join(P.HERE, 'topdf.js'), h, out], check=True); print('PDF in %.0f s, %.1f MB' % (time.time() - t, os.path.getsize(out) / 1e6))
