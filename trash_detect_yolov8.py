"""K230 COCO trash-detection prototype: display/terminal only, no UART.

The model's post-processing coordinate system is deliberately fixed at
640x640, which is also the coordinate system required by the STM32 protocol.
This first version only accepts COCO bottle (39) and cup (41) candidates.
"""

from libs.PipeLine import PipeLine
from libs.YOLO import YOLOv8
import gc
import time


MODEL_PATH = "/sdcard/examples/kmodel/yolov8n_320.kmodel"
MODEL_INPUT_SIZE = [320, 320]
COORD_SIZE = [640, 640]      # Detection/post-process and robot-protocol coordinates.
DISPLAY_MODE = "virt"       # No physical LCD/HDMI panel: preview in CanMV IDE only.
CONFIDENCE_THRESHOLD = 0.35
NMS_THRESHOLD = 0.45
MAX_BOXES = 30
REPORT_INTERVAL_MS = 500

COCO_LABELS = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck",
    "boat", "traffic light", "fire hydrant", "stop sign", "parking meter", "bench",
    "bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra",
    "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
    "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove",
    "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup", "fork",
    "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange", "broccoli",
    "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch", "potted plant",
    "bed", "dining table", "toilet", "tv", "laptop", "mouse", "remote", "keyboard",
    "cell phone", "microwave", "oven", "toaster", "sink", "refrigerator", "book",
    "clock", "vase", "scissors", "teddy bear", "hair drier", "toothbrush",
]

TARGET_IDS = (39, 41)  # COCO: bottle, cup
TARGET_COLOR = (255, 0, 255, 0)  # ARGB green
CENTER_COLOR = (255, 255, 255, 0)  # ARGB yellow


def clamp_639(value):
    value = int(round(value))
    if value < 0:
        return 0
    if value > 639:
        return 639
    return value


def target_candidates(result):
    """Return target dicts in a deterministic order: largest area first."""
    candidates = []
    if not result or not result[0]:
        return candidates

    boxes, class_ids, scores = result[0], result[1], result[2]
    for index in range(len(boxes)):
        class_id = int(class_ids[index])
        if class_id not in TARGET_IDS:
            continue

        x, y, width, height = boxes[index]
        x = int(round(x))
        y = int(round(y))
        width = max(1, int(round(width)))
        height = max(1, int(round(height)))
        candidates.append({
            "label": COCO_LABELS[class_id],
            "score": float(scores[index]),
            "x": x,
            "y": y,
            "w": width,
            "h": height,
            "cx": clamp_639(x + width / 2),
            "cy": clamp_639(y + height / 2),
            "area": width * height,
        })

    candidates.sort(key=lambda item: (-item["area"], -item["score"], item["label"]))
    return candidates


def scale_x(value, display_width):
    return int(value * display_width / COORD_SIZE[0])


def scale_y(value, display_height):
    return int(value * display_height / COORD_SIZE[1])


def draw_overlay(osd_img, display_size, candidates):
    """Draw 640x640 detection coordinates on the actual HDMI/IDE surface."""
    display_width, display_height = display_size
    osd_img.clear()
    center_x = scale_x(320, display_width)
    center_y = scale_y(320, display_height)
    osd_img.draw_line(center_x, 0, center_x, display_height - 1,
                      color=CENTER_COLOR, thickness=2)
    osd_img.draw_line(0, center_y, display_width - 1, center_y,
                      color=CENTER_COLOR, thickness=2)
    osd_img.draw_circle(center_x, center_y, 6, color=CENTER_COLOR, thickness=2)

    for index in range(len(candidates)):
        target = candidates[index]
        x = scale_x(target["x"], display_width)
        y = scale_y(target["y"], display_height)
        width = max(1, scale_x(target["w"], display_width))
        height = max(1, scale_y(target["h"], display_height))
        cx = scale_x(target["cx"], display_width)
        cy = scale_y(target["cy"], display_height)
        osd_img.draw_rectangle(x, y, width, height,
                               color=TARGET_COLOR, thickness=3)
        osd_img.draw_circle(cx, cy, 5, color=TARGET_COLOR, fill=True)
        prefix = "PRIMARY " if index == 0 else ""
        text = "%s%s %d,%d %.2f" % (
            prefix, target["label"], target["cx"], target["cy"], target["score"]
        )
        osd_img.draw_string_advanced(x, max(0, y - 28), 20,
                                     text, color=TARGET_COLOR)


def main():
    pipeline = None
    detector = None
    last_report = 0
    print("TRASH DETECT V1: display/terminal only; UART is NOT opened.")
    print("Model:", MODEL_PATH)
    print("Targets: bottle, cup; coordinates: 640x640; stop with IDE Stop.")

    try:
        pipeline = PipeLine(
            rgb888p_size=COORD_SIZE,
            display_mode=DISPLAY_MODE,
            display_size=COORD_SIZE,
        )
        pipeline.create(to_ide=True)
        preview_size = pipeline.get_display_size()
        print("IDE preview:", preview_size[0], "x", preview_size[1])

        detector = YOLOv8(
            task_type="detect",
            mode="video",
            kmodel_path=MODEL_PATH,
            labels=COCO_LABELS,
            rgb888p_size=COORD_SIZE,
            model_input_size=MODEL_INPUT_SIZE,
            display_size=COORD_SIZE,
            conf_thresh=CONFIDENCE_THRESHOLD,
            nms_thresh=NMS_THRESHOLD,
            max_boxes_num=MAX_BOXES,
            debug_mode=0,
        )
        detector.config_preprocess()

        while True:
            frame = pipeline.get_frame()
            result = detector.run(frame)
            candidates = target_candidates(result)
            draw_overlay(pipeline.osd_img, preview_size, candidates)
            pipeline.show_image()

            now = time.ticks_ms()
            if time.ticks_diff(now, last_report) >= REPORT_INTERVAL_MS:
                last_report = now
                if candidates:
                    target = candidates[0]
                    print("PRIMARY,%s,%d,%d,score=%.2f,count=%d" % (
                        target["label"], target["cx"], target["cy"],
                        target["score"], len(candidates)
                    ))
                else:
                    print("NO_TARGET")
            gc.collect()

    except KeyboardInterrupt:
        print("Trash detector stopped")
    except Exception as exc:
        print("Trash detector error:", exc)
    finally:
        if detector is not None:
            try:
                detector.deinit()
            except Exception:
                pass
        if pipeline is not None:
            try:
                pipeline.destroy()
            except Exception:
                pass
        gc.collect()


if __name__ == "__main__":
    main()
