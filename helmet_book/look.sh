#!/bin/bash
# look.sh out.png [dpi]: pictures of the pages of cache/part.pdf, for looking at them
rm -f cache/look-*.png; pdftoppm -r ${1:-80} -png cache/part.pdf cache/look; ls cache/look-*.png
