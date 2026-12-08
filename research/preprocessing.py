"""Image normalization and foreground preprocessing."""

import cv2
import numpy as np

IMAGE_SIZE = (112, 112)


def apply_white_balance(image):
    image_float = image.astype(np.float32)

    b_avg = np.mean(image_float[:, :, 0])
    g_avg = np.mean(image_float[:, :, 1])
    r_avg = np.mean(image_float[:, :, 2])

    avg = (b_avg + g_avg + r_avg) / 3.0

    image_float[:, :, 0] *= avg / (b_avg + 1e-7)
    image_float[:, :, 1] *= avg / (g_avg + 1e-7)
    image_float[:, :, 2] *= avg / (r_avg + 1e-7)

    return np.clip(image_float, 0, 255).astype(np.uint8)


def create_fast_mask(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    saturation = hsv[:, :, 1]
    value = hsv[:, :, 2]

    mask_dark = gray < 245
    mask_saturated = saturation > 25
    mask_not_white = value < 248

    mask = np.logical_or(mask_dark, mask_saturated)
    mask = np.logical_or(mask, mask_not_white)
    mask = mask.astype(np.uint8) * 255

    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, otsu_mask = cv2.threshold(
        blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    edges = cv2.Canny(blurred, 35, 120)
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)

    mask = cv2.bitwise_or(mask, edges)
    mask = cv2.bitwise_or(mask, otsu_mask)

    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)

    return mask


def preprocess_image(image):
    image = apply_white_balance(image)
    resized = cv2.resize(image, (192, 192))

    mask = create_fast_mask(resized)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    valid_contours = [contour for contour in contours if cv2.contourArea(contour) > 80]

    if len(valid_contours) == 0:
        cropped = cv2.resize(resized, IMAGE_SIZE)
        cropped_mask = cv2.resize(mask, IMAGE_SIZE)
        return cropped, cropped_mask

    x_min = 192
    y_min = 192
    x_max = 0
    y_max = 0

    for contour in valid_contours:
        x, y, w, h = cv2.boundingRect(contour)

        x_min = min(x_min, x)
        y_min = min(y_min, y)
        x_max = max(x_max, x + w)
        y_max = max(y_max, y + h)

    padding = 16

    x_min = max(0, x_min - padding)
    y_min = max(0, y_min - padding)
    x_max = min(192, x_max + padding)
    y_max = min(192, y_max + padding)

    cropped = resized[y_min:y_max, x_min:x_max]
    cropped_mask = mask[y_min:y_max, x_min:x_max]

    if cropped.size == 0:
        cropped = resized
        cropped_mask = mask

    cropped = cv2.resize(cropped, IMAGE_SIZE)
    cropped_mask = cv2.resize(cropped_mask, IMAGE_SIZE)

    return cropped, cropped_mask
