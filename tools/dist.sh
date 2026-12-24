#!/bin/sh
# assemble the static site (no bundler): dist/index.html + src + assets
set -e; cd "$(dirname "$0")/.."; mkdir -p dist; rm -f dist/index.html; rm -Rf dist/src dist/assets
cp -r src dist/src; cp -r public/assets dist/assets; sed "s#./public/assets/#./assets/#" index.html > dist/index.html
du -sh dist; find dist -type f | wc -l
