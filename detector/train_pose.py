"""Train the can pose detector (Ultralytics YOLO-pose) with a fixed keypoint-visibility loss.

    python detector/train_pose.py --data ~/can_data/yolo/v2/data.yaml --model yolo11m-pose.pt \
        --imgsz 1280 --epochs 30 --batch 8 --name m1280_v2

The keypoint count comes from the dataset's kpt_shape (9 since v3; see detector/sim/gen_cans.py). To fine-tune an
8-keypoint model on 9-keypoint data, first widen its head with detector/expand_kpts.py (keeps every learned weight).

Why the patch: real photos (Open Images, Roboflow) only have boxes, so their keypoints are written
with visibility 0. Stock Ultralytics trains each keypoint's confidence toward "visibility != 0" for
every matched box, so those boxes taught the model that keypoints on real-looking cans are absent:
v1 gave keypoint confidence 0.0 on every real OAK-D frame. Here boxes with no keypoint labels at all
are left out of the keypoint-confidence loss (their position loss was already masked out).
"""
import argparse
from pathlib import Path

import torch
from ultralytics import YOLO
from ultralytics.utils import loss as uloss
from ultralytics.data import augment as uaug
from ultralytics.utils.ops import xyxy2xywh

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from blur import random_defocus, random_sweep_blur  # noqa: E402


def calculate_keypoints_loss(self, masks, target_gt_idx, keypoints, stride_tensor, target_bboxes, pred_kpts):
    kpts_loss = 0
    kpts_obj_loss = 0
    if masks.any():
        target_bboxes /= stride_tensor
        gt_kpt = keypoints[masks.nonzero(as_tuple=True)[0], target_gt_idx[masks]]
        gt_kpt[..., :2].div_(stride_tensor.view(1, -1).expand(masks.shape[0], -1)[masks][:, None, None])
        area = xyxy2xywh(target_bboxes[masks])[:, 2:].prod(1, keepdim=True)
        pred_kpt = pred_kpts[masks]
        kpt_mask = gt_kpt[..., 2] != 0
        kpts_loss = self.keypoint_loss(pred_kpt, gt_kpt, kpt_mask, area)
        if pred_kpt.shape[-1] == 3:
            labeled = kpt_mask.any(1)  # boxes that carry keypoint labels (sim); real box-only ones are skipped
            if labeled.any():
                kpts_obj_loss = self.bce_pose(pred_kpt[labeled][..., 2], kpt_mask[labeled].float())
            else:
                kpts_obj_loss = pred_kpt[..., 2].sum() * 0.0
    return kpts_loss, kpts_obj_loss


uloss.v8PoseLoss.calculate_keypoints_loss = calculate_keypoints_loss

# Motion blur from pan-tilt sweeps. RandomHSV runs only in the training pipeline (after mosaic and the
# affine resize, so blur lengths are in final training pixels), so hooking it leaves validation clean.
# Defocus (disk or Gaussian) goes through the same hook, before the sweep blur.
BLUR_P = 0.0
DEFOCUS_P = 0.0
_hsv_call = uaug.RandomHSV.__call__


def _hsv_then_blur(self, labels):
    labels = _hsv_call(self, labels)
    if DEFOCUS_P > 0:
        labels["img"] = random_defocus(labels["img"], p=DEFOCUS_P)
    if BLUR_P > 0:
        labels["img"] = random_sweep_blur(labels["img"], p=BLUR_P)
    return labels


uaug.RandomHSV.__call__ = _hsv_then_blur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", default="yolo11m-pose.pt")
    ap.add_argument("--imgsz", type=int, default=1280)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--name", required=True)
    ap.add_argument("--project", default=str(Path.home() / "can_data/runs"))
    ap.add_argument("--close-mosaic", type=int, default=8)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--blur-p", type=float, default=0.0, help="fraction of training images given sweep motion blur (see blur.py)")
    ap.add_argument("--defocus-p", type=float, default=0.0, help="fraction of training images given defocus blur (see blur.py)")
    ap.add_argument("--lr0", type=float, default=0.01)
    ap.add_argument("--patience", type=int, default=12,
                    help="early-stopping epochs; use 0 for fine-tunes, whose val score dips after warmup and can stay below epoch 1 for a while")
    a = ap.parse_args()
    global BLUR_P, DEFOCUS_P
    BLUR_P, DEFOCUS_P = a.blur_p, a.defocus_p
    assert uloss.v8PoseLoss.calculate_keypoints_loss is calculate_keypoints_loss
    YOLO(a.model).train(data=str(Path(a.data).expanduser()), epochs=a.epochs, imgsz=a.imgsz, batch=a.batch,
                        patience=a.patience, project=a.project, name=a.name, exist_ok=True, workers=a.workers,
                        cos_lr=True, lr0=a.lr0, close_mosaic=a.close_mosaic, hsv_h=0.02, hsv_s=0.6, hsv_v=0.5, degrees=3.0)


if __name__ == "__main__":
    torch.backends.cudnn.benchmark = True
    main()
