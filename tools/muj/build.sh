#!/bin/bash
# Manipal University Jaipur from open data: bash tools/muj/build.sh datadir. Runs the Delhi tools (tools/ncr) on a small window round the campus; what differs is in make.py, campus.py, models.py and finish.py
# datadir holds: osm/map.osm (live OSM), bld.src.parquet and place.parquet (Overture, tools/ncr/get.py), height4m.npz (hr.py), dem.npz (dem.py), sat.npz (sat.py, +-8192 m at 8 m), trees2.src.npz (trees2.py)
set -e; HERE=$(cd "$(dirname "$0")" && pwd); N=$HERE/../ncr; P=$(cd "$HERE/../.." && pwd)/public/muj; cd "$1"; mkdir -p "$P"/s "$P"/v tiles t
python3 "$HERE/make.py"
python3 -c "
import numpy as np,sys;sys.path.insert(0,'$HERE');from osm import *
q=np.load('trees2.npz');np.savez('trees.npz',x=(q['x']+OX-600000).astype(np.float32),y=(OY-q['z']-3100000).astype(np.float32),h=q['h'])"
sed "s/77.229510,28.612912/75.5638,26.84265/g" "$N/bake.py" > t/bake.py; python3 t/bake.py 0 0 -2048,-2048,2047,2047
ALL=1 node "$N/split.mjs" "$PWD/tiles"; cp tiles/*_*.bin "$P"/
cp tiles/index.json g/tiles/; (cd g && python3 "$N/graph.py" "$P")
for f in sattiles vegtiles; do sed "s/-38912,-32768/-8192,-8192/;s#/home/claude/sketchracer/public/ncr#$P#;s/^print(n\/1e6.*/print(n\/1e6,'MB')/" "$N/$f.py" > t/$f.py; python3 t/$f.py; done
sed "s#/home/claude/ncr/#$PWD/#g;s/+38912/+8192/;s/+32768/+8192/;s#open(os.path.dirname(os.path.abspath(__file__))+'/repair.py')#open('$N/repair.py')#" "$N/street_trees.py" > t/street_trees.py; python3 t/street_trees.py "$P"
python3 "$HERE/finish.py" "$P"; du -sh "$P"
python3 "$HERE/pits.py" "$P" # the street trees of Vinayak Marg into the pits of its footpaths; after models.py, before clutter.py
python3 "$HERE/open.py" "$P" # last of all, after models.py: no trees before the Old Mess
# One model by itself, everything else left alone: MERGE=1 python3 models.py publicdir id ... (its hedges, bushes and palms go to plants.json, see plants.py)
