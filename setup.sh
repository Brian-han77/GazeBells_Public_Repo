#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

python3.10 -m venv .venv
sed -E '/^(keras|tensorflow|tensorflow-estimator|tensorboard)==/d' \
  requirements.txt > .venv/requirements-gazebells.txt
.venv/bin/python -m pip install -r .venv/requirements-gazebells.txt \
  tensorflow==2.16.2 keras==3.10.0

models=".venv/lib/python3.10/python/webeyetrack/model_weights"
base_url="https://raw.githubusercontent.com/RedForestAI/WebEyeTrack/75fbd2f5f784f2eb3a39675a8dcbf1b01c697f1c/python/webeyetrack/model_weights"
mkdir -p "$models"

for model in face_landmarker_v2_with_blendshapes.task blazegaze_mpiifacegaze.keras; do
  curl -fsSL "$base_url/$model" -o "$models/$model"
done