"""Shape descriptors and visual object cues."""

import cv2
import numpy as np

from .preprocessing import IMAGE_SIZE, preprocess_image


def extract_shape_features(cropped, mask):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    valid_contours = [contour for contour in contours if cv2.contourArea(contour) > 40]

    if len(valid_contours) == 0:
        return np.zeros(25, dtype=np.float32)

    largest = max(valid_contours, key=cv2.contourArea)

    area = cv2.contourArea(largest)
    perimeter = cv2.arcLength(largest, True)

    x, y, w, h = cv2.boundingRect(largest)

    image_area = IMAGE_SIZE[0] * IMAGE_SIZE[1]
    bbox_area = w * h

    area_ratio = area / image_area
    bbox_ratio = bbox_area / image_area
    aspect_ratio = w / (h + 1e-7)
    extent = area / (bbox_area + 1e-7)
    perimeter_ratio = perimeter / (2 * (IMAGE_SIZE[0] + IMAGE_SIZE[1]))
    width_ratio = w / IMAGE_SIZE[0]
    height_ratio = h / IMAGE_SIZE[1]
    center_x_ratio = (x + (w / 2.0)) / IMAGE_SIZE[0]
    center_y_ratio = (y + (h / 2.0)) / IMAGE_SIZE[1]

    hull = cv2.convexHull(largest)
    hull_area = cv2.contourArea(hull)
    solidity = area / (hull_area + 1e-7)

    gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(cropped, cv2.COLOR_BGR2HSV)

    mask_bool = mask > 0

    if np.sum(mask_bool) < 40:
        mask_bool = np.ones(mask.shape, dtype=bool)

    mean_gray = np.mean(gray[mask_bool]) / 255.0
    mean_saturation = np.mean(hsv[:, :, 1][mask_bool]) / 255.0
    mean_value = np.mean(hsv[:, :, 2][mask_bool]) / 255.0

    circularity = (4.0 * np.pi * area) / ((perimeter * perimeter) + 1e-7)
    equivalent_diameter_ratio = np.sqrt((4.0 * area) / (np.pi + 1e-7)) / IMAGE_SIZE[0]

    edges = cv2.Canny(gray, 45, 130)
    edge_density = np.sum((edges > 0) & mask_bool) / (np.sum(mask_bool) + 1e-7)
    contour_count_ratio = min(len(valid_contours), 12) / 12.0

    moments = cv2.moments(largest)
    hu_moments = cv2.HuMoments(moments).flatten()
    hu_moments = -np.sign(hu_moments) * np.log10(np.abs(hu_moments) + 1e-12)
    hu_moments = np.clip(hu_moments / 10.0, -1.0, 1.0)

    features = np.array(
        [
            area_ratio,
            bbox_ratio,
            aspect_ratio,
            extent,
            perimeter_ratio,
            width_ratio,
            height_ratio,
            solidity,
            mean_gray,
            mean_saturation,
            mean_value,
            area_ratio * height_ratio,
            circularity,
            equivalent_diameter_ratio,
            contour_count_ratio,
            edge_density,
            center_x_ratio,
            center_y_ratio,
            *hu_moments,
        ],
        dtype=np.float32,
    )

    return features


def extract_object_cues(image):
    cropped, mask = preprocess_image(image)
    hsv = cv2.cvtColor(cropped, cv2.COLOR_BGR2HSV)

    mask_bool = mask > 0

    if np.sum(mask_bool) < 40:
        mask_bool = np.ones(mask.shape, dtype=bool)

    hue = hsv[:, :, 0]
    saturation = hsv[:, :, 1]
    value = hsv[:, :, 2]

    transparent_like = (saturation < 65) & (value > 120) & mask_bool

    blue_like = (hue >= 85) & (hue <= 135) & (saturation > 45) & mask_bool

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    aspect_ratio = 1.0
    height_ratio = 0.0
    width_ratio = 0.0

    valid_contours = [contour for contour in contours if cv2.contourArea(contour) > 40]

    if len(valid_contours) > 0:
        largest = max(valid_contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest)

        aspect_ratio = w / (h + 1e-7)
        height_ratio = h / IMAGE_SIZE[1]
        width_ratio = w / IMAGE_SIZE[0]

    cues = {
        "transparent_ratio": float(
            np.sum(transparent_like) / (np.sum(mask_bool) + 1e-7)
        ),
        "blue_ratio": float(np.sum(blue_like) / (np.sum(mask_bool) + 1e-7)),
        "aspect_ratio": float(aspect_ratio),
        "height_ratio": float(height_ratio),
        "width_ratio": float(width_ratio),
    }

    return cues
