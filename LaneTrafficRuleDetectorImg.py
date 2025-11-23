import argparse
import time
from pathlib import Path
import requests
import random
import os
import glob
import cv2
import torch
import torch.backends.cudnn as cudnn
from numpy import random

from models.experimental import attempt_load
from utils.datasets import LoadImages
from utils.general import (
    check_img_size, non_max_suppression, apply_classifier, scale_coords
)
from utils.plots import plot_one_box
from utils.torch_utils import select_device, load_classifier, time_synchronized


def detect(opt):
    source, weights, view_img, save_txt, imgsz = (
        opt.source,
        opt.weights,
        opt.view_img,
        opt.save_txt,
        opt.img_size,
    )

    # Initialize
    device = select_device(opt.device)
    half = device.type != 'cpu'
    cudnn.benchmark = True

    # Load YOLO model
    model = attempt_load(weights, map_location=device)
    stride = int(model.stride.max())
    imgsz = check_img_size(imgsz, s=stride)

    # ---------------------------
    # FIX Upsample issue (PyTorch 2.x)
    # ---------------------------
    import torch.nn as nn
    for m in model.modules():
        if isinstance(m, nn.Upsample):
            m.recompute_scale_factor = False
    # ---------------------------

    if half:
        model.half()

    classify = False
    if classify:
        modelc = load_classifier(name="resnet101", n=2)
        modelc.load_state_dict(
            torch.load("weights/resnet101.pt", map_location=device)["model"]
        ).to(device).eval()

    # Clean laneOutput
    os.makedirs("laneOutput", exist_ok=True)
    for f in glob.glob("laneOutput/*"):
        try:
            os.remove(f)
        except:
            pass

    existingOutputs = []
    imgCounter = 0

    try:
        dataset = LoadImages(source, img_size=imgsz, stride=stride)
        names = model.module.names if hasattr(model, "module") else model.names
        colors = [[random.randint(0, 255) for _ in range(3)] for _ in names]

        print(f"\nLoaded Classes: {names}\n")

        # Warmup
        if device.type != "cpu":
            model(
                torch.zeros(1, 3, imgsz, imgsz)
                .to(device)
                .type_as(next(model.parameters()))
            )

        # -----------------------------------
        # PROCESS EACH IMAGE IN FOLDER
        # -----------------------------------
        for path, img, im0s, vid_cap in dataset:

            img = torch.from_numpy(img).to(device)
            img = img.half() if half else img.float()
            img /= 255.0
            if img.ndimension() == 3:
                img = img.unsqueeze(0)

            # YOLO inference
            pred = model(img, augment=opt.augment)[0]

            # NMS
            pred = non_max_suppression(
                pred,
                opt.conf_thres,
                opt.iou_thres,
                classes=opt.classes,
                agnostic=opt.agnostic_nms,
            )

            # Process detections
            for i, det in enumerate(pred):
                im0 = im0s.copy()

                if len(det):
                    det[:, :4] = scale_coords(
                        img.shape[2:], det[:, :4], im0.shape
                    ).round()

                    for *xyxy, conf, cls in det:

                        c = int(cls)
                        label = f"{names[c]} {conf:.2f}"
                        plot_one_box(
                            xyxy, im0, label=label, color=colors[c], line_thickness=3
                        )

                        # -----------------------------------
                        # DETECT RIDER
                        # -----------------------------------
                        if names[c] == "Rider":
                            print(f"\nProcessing Rider: {xyxy}")

                            rider_helmet_status = None
                            rider_lp_status = None
                            rider_lp_number = None
                            no_of_passengers = 0

                            x1, y1, x2, y2 = (
                                int(xyxy[0]) - 10,
                                int(xyxy[1]) - 10,
                                int(xyxy[2]) + 10,
                                int(xyxy[3]) + 10,
                            )

                            try:
                                roi = im0s[y1:y2, x1:x2]
                                cv2.imwrite("rider.png", roi)
                            except:
                                roi = im0s
                                cv2.imwrite("rider.png", im0s)

                            # Run YOLO again on rider region
                            rid_dataset = LoadImages("rider.png", img_size=imgsz)

                            for rid_path, rid_img, rid_im0s, _ in rid_dataset:

                                rid_img = torch.from_numpy(rid_img).to(device)
                                rid_img = (
                                    rid_img.half() if half else rid_img.float()
                                )
                                rid_img /= 255.0

                                if rid_img.ndimension() == 3:
                                    rid_img = rid_img.unsqueeze(0)

                                rid_pred = model(rid_img, augment=opt.augment)[0]
                                rid_pred = non_max_suppression(
                                    rid_pred,
                                    opt.conf_thres,
                                    opt.iou_thres,
                                    classes=opt.classes,
                                    agnostic=opt.agnostic_nms,
                                )

                                for rid_det in rid_pred:
                                    if len(rid_det):

                                        rid_det[:, :4] = scale_coords(
                                            rid_img.shape[2:],
                                            rid_det[:, :4],
                                            rid_im0s.shape,
                                        ).round()

                                        for *xyxy, rid_conf, cls in rid_det:
                                            rid_c = int(cls)

                                            if names[rid_c] == "Helmet":
                                                rider_helmet_status = True
                                                no_of_passengers += 1

                                            if names[rid_c] == "No Helmet":
                                                rider_helmet_status = False
                                                no_of_passengers += 1

                                            if names[rid_c] == "LP":

                                                cv2.imwrite("rider_lp.png", roi)

                                                with open("rider_lp.png", "rb") as fp:
                                                    response = requests.post(
                                                        "https://api.platerecognizer.com/v1/plate-reader/",
                                                        data=dict(regions=["in"]),
                                                        files=dict(upload=fp),
                                                        headers={
                                                            "Authorization": "Token 286a048d66a997b41b9d39278b1446816eee9fe1"
                                                        },
                                                    )
                                                    try:
                                                        rider_lp_number = response.json()["results"][0]["plate"]
                                                    except:
                                                        rider_lp_number = None

                                                rider_lp_status = True
                                                os.remove("rider_lp.png")

                            # -----------------------------------
                            # SAVE OUTPUT SAFELY
                            # -----------------------------------
                            output_str = (
                                f"{rider_helmet_status}\n"
                                f"{rider_lp_status}\n"
                                f"{rider_lp_number}\n"
                                f"{no_of_passengers}\n"
                                f"Signal Breaked"
                            )

                            outfile = f"laneOutput/Det_{imgCounter}.png"
                            txtfile = f"laneOutput/Det_{imgCounter}.txt"

                            cv2.imwrite(outfile, im0)

                            with open(txtfile, "w") as f:
                                f.write(outfile + "\n" + output_str)

                            existingOutputs.append(output_str)
                            imgCounter += 1

    except Exception as e:
        print("\nERROR:", e)

    if imgCounter == 0:
        with open("laneOutput/empty.txt", "w") as f:
            f.write("No violation detected.")


def start_detecttion(folder_path=None):

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--weights",
        nargs="+",
        type=str,
        default="./runs/train/finalModel/weights/best.pt",
    )
    parser.add_argument(
        "--source",
        type=str,
        default="dataset/test/",
    )
    parser.add_argument("--img-size", type=int, default=448)
    parser.add_argument("--conf-thres", type=float, default=0.25)
    parser.add_argument("--iou-thres", type=float, default=0.45)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--view-img", action="store_true")
    parser.add_argument("--save-txt", action="store_true")
    parser.add_argument("--save-conf", action="store_true")
    parser.add_argument("--save-crop", action="store_true")
    parser.add_argument("--nosave", action="store_true")
    parser.add_argument("--classes", nargs="+", type=int)
    parser.add_argument("--agnostic-nms", action="store_true")
    parser.add_argument("--augment", action="store_true")
    parser.add_argument("--update", action="store_true")
    parser.add_argument("--project", default="runs/detect")
    parser.add_argument("--name", default="exp")
    parser.add_argument("--exist-ok", action="store_true")

    opt = parser.parse_args([])

    if folder_path:
        opt.source = folder_path

    print(f"\n🔍 Running detection on folder: {opt.source}\n")

    detect(opt)


# DEFAULT RUN
if __name__ == "__main__":
    start_detecttion("dataset/test/")
