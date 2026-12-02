#!/usr/bin/env bash
# Downloads the inputs the face pipeline needs into tools/faces/assets/.
#  - sg.png / sg2.png: NVIDIA StyleGAN sample grids (AI-generated faces, not real people).
#    License: CC BY-NC 4.0 -> fine for the prototype, NOT for a commercial release.
#  - lbfmodel.yaml: OpenCV LBF facial landmark model (68 points).
set -euo pipefail
cd "$(dirname "$0")/assets"
curl -fsSL -o sg.png  https://raw.githubusercontent.com/NVlabs/stylegan/master/stylegan-teaser.png
curl -fsSL -o sg2.png https://raw.githubusercontent.com/NVlabs/stylegan2/master/docs/stylegan2-teaser-1024x256.png
curl -fsSL -o lbfmodel.yaml https://raw.githubusercontent.com/kurnianggoro/GSOC2017/master/data/lbfmodel.yaml
echo "assets ready"
