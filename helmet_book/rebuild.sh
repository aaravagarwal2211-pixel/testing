#!/bin/bash
# Builds the book from the two helmets: measurements, pictures, sums, PDF.  Run it again when a helmet has changed.  For a new text python3 finish.py is enough.
set -e; cd "$(dirname "$0")"; mkdir -p cache; step() { echo "== $* ($SECONDS s)"; }
step data; python3 data.py old & a=$!; python3 data.py new; wait $a
step head; python3 head56.py; step boxes; python3 boxes.py
step room and sums; python3 room.py & a=$!; python3 sums.py > cache/sums.log; wait $a
step drawings; python3 make_drawings.py
step book; python3 finish.py; step done
