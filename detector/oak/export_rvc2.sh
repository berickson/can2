#!/bin/bash
# Convert a trained Ultralytics pose model to a blob for the original OAK-D (RVC2, Myriad X).
#   detector/oak/export_rvc2.sh ~/can_data/runs/n640_v1/weights/best.pt 384 640 6
# args: weights, input height, input width, SHAVE count (default 6; 16 SHAVEs total, the
# camera pipeline uses some). Output: <weights dir>/<name>_<w>x<h>_<s>shave.blob
#
# Steps: Ultralytics -> ONNX (opset 12), OpenVINO 2022.3 mo -> FP16 IR (input U8 BGR, scaled
# by 1/255 inside the model), compile_tool offline (MYRIAD_ENABLE_MX_BOOT NO lets it compile
# without a device). OpenVINO 2022.3 is the last version with the MYRIAD plugin.
# Needs: ~/can_data/.venv (ultralytics), ~/can_data/.venv-ov (pip openvino-dev==2022.3.2),
# docker image ghcr.io/luxonis/modelconverter-rvc2:2022.3.0-latest (for compile_tool).
set -e
PT="$(realpath "$1")"; H="${2:-384}"; W="${3:-640}"; S="${4:-6}"
DIR="$(dirname "$PT")"; NAME="$(basename "$PT" .pt)"
ONNX="$DIR/$NAME.onnx"
~/can_data/.venv/bin/python - <<EOF
from ultralytics import YOLO
YOLO("$PT").export(format="onnx", imgsz=[$H, $W], opset=12, simplify=True)
EOF
~/can_data/.venv-ov/bin/mo --input_model "$ONNX" --compress_to_fp16 --reverse_input_channels --scale 255 \
  --output_dir "$DIR/ir_${W}x${H}" > /dev/null
printf 'MYRIAD_ENABLE_MX_BOOT NO\nMYRIAD_NUMBER_OF_SHAVES %s\nMYRIAD_NUMBER_OF_CMX_SLICES %s\nMYRIAD_THROUGHPUT_STREAMS 1\n' "$S" "$S" > "$DIR/rvc2.conf"
chmod -R a+rwX "$DIR"
docker run --rm -v "$DIR:/m" --entrypoint bash ghcr.io/luxonis/modelconverter-rvc2:2022.3.0-latest -c \
  "cd /m && compile_tool -m ir_${W}x${H}/$NAME.xml -d MYRIAD -ip U8 -c rvc2.conf -o ${NAME}_${W}x${H}_${S}shave.blob"
ls -la "$DIR/${NAME}_${W}x${H}_${S}shave.blob"
