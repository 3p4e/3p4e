#!/bin/bash
# Build v3/title3d.min.js from v3/src/title3d.src.js (three.js + opentype.js, tree-shaken, minified, one file, no CDN).
#   cd v3/src && npm install && bash build_title3d.sh
set -e; cd "$(dirname "$0")"
npx esbuild title3d.src.js --bundle --minify --format=iife --target=es2019 --legal-comments=eof --outfile=../title3d.min.js
ls -l ../title3d.min.js; gzip -c ../title3d.min.js | wc -c
