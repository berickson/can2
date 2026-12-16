#!/bin/bash
# Run the synthetic can generator headless in the Isaac Sim 6.0.1 container.
#   detector/sim/run_gen.sh --out /data/sim/train_s1 --frames 2000 --seed 1
# /work = this repo's detector/ folder, /data = $CAN_DATA (default ~/can_data, outside git).
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
CAN_DATA="${CAN_DATA:-$HOME/can_data}"
ISAAC_DATA="${ISAAC_SIM_DATA:-$HOME/docker/isaac-sim}"
mkdir -p "$CAN_DATA/sim" && chmod 777 "$CAN_DATA/sim"
exec docker run --rm --name "${DOCKER_NAME:-cangen_$$}" --gpus all --network=host --user 1234:1234 \
  -e ACCEPT_EULA=Y -e PRIVACY_CONSENT=Y \
  -v "$ISAAC_DATA/cache/main:/isaac-sim/.cache:rw" \
  -v "$ISAAC_DATA/cache/computecache:/isaac-sim/.nv/ComputeCache:rw" \
  -v "$ISAAC_DATA/logs:/isaac-sim/.nvidia-omniverse/logs:rw" \
  -v "$ISAAC_DATA/config:/isaac-sim/.nvidia-omniverse/config:rw" \
  -v "$ISAAC_DATA/data:/isaac-sim/.local/share/ov/data:rw" \
  -v "$HERE:/work:ro" -v "$CAN_DATA:/data:rw" \
  --entrypoint /isaac-sim/python.sh \
  nvcr.io/nvidia/isaac-sim:6.0.1 /work/sim/gen_cans.py "$@"
