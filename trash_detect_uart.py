"""K230 vision-to-STM32 integration test.

Detect COCO bottle/cup and send only a real primary target as
TRASH,<x>,<y>\n at no more than 10 Hz.  No frame is sent when no target is
detected.  This script uses the verified WonderMK side UART mapping:
UART3 TX=GPIO50, RX=GPIO51, 115200 8N1.
"""

from libs.PipeLine import PipeLine
from libs.YOLO import YOLOv8
from machine import FPIOA, UART
from trash_detect_yolov8 import (
    COCO_LABELS, COORD_SIZE, CONFIDENCE_THRESHOLD, DISPLAY_MODE, MAX_BOXES,
    MODEL_INPUT_SIZE, MODEL_PATH, NMS_THRESHOLD, draw_overlay, target_candidates,
)
import gc
import time


UART_TX_GPIO = 50
UART_RX_GPIO = 51
UART_BAUDRATE = 115200
SEND_INTERVAL_MS = 100
REPORT_INTERVAL_MS = 500


def configure_uart():
    fpioa = FPIOA()
    fpioa.set_function(UART_TX_GPIO, FPIOA.UART3_TXD)
    fpioa.set_function(UART_RX_GPIO, FPIOA.UART3_RXD)
    return UART(
        UART.UART3,
        baudrate=UART_BAUDRATE,
        bits=UART.EIGHTBITS,
        parity=UART.PARITY_NONE,
        stop=UART.STOPBITS_ONE,
    )


def print_stm32_lines(uart, rx_text):
    data = uart.read()
    if data is None:
        return rx_text
    try:
        rx_text += data.decode("utf-8", "replace")
    except Exception:
        rx_text += str(data)
    while "\n" in rx_text:
        line, rx_text = rx_text.split("\n", 1)
        line = line.strip()
        if line:
            print("STM32:", line)
    return rx_text


def main():
    pipeline = None
    detector = None
    uart = None
    last_send_ms = 0
    last_report_ms = 0
    rx_text = ""

    print("TRASH FOLLOW V1: UART3 GPIO50/51, 115200 8N1")
    print("Sends only valid bottle/cup targets at <= 10 Hz; no target = silent.")

    try:
        uart = configure_uart()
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
            rx_text = print_stm32_lines(uart, rx_text)
            frame = pipeline.get_frame()
            result = detector.run(frame)
            candidates = target_candidates(result)
            draw_overlay(pipeline.osd_img, preview_size, candidates)
            pipeline.show_image()

            now = time.ticks_ms()
            if candidates and time.ticks_diff(now, last_send_ms) >= SEND_INTERVAL_MS:
                target = candidates[0]
                uart.write("TRASH,%d,%d\n" % (target["cx"], target["cy"]))
                last_send_ms = now

            if time.ticks_diff(now, last_report_ms) >= REPORT_INTERVAL_MS:
                last_report_ms = now
                if candidates:
                    target = candidates[0]
                    print("TX,TRASH,%d,%d,%s,score=%.2f" % (
                        target["cx"], target["cy"], target["label"], target["score"]
                    ))
                else:
                    print("NO_TARGET (no UART frame sent)")
            gc.collect()

    except KeyboardInterrupt:
        print("Trash follow stopped")
    except Exception as exc:
        print("Trash follow error:", exc)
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
        if uart is not None:
            try:
                uart.deinit()
            except Exception:
                pass
        gc.collect()


if __name__ == "__main__":
    main()
