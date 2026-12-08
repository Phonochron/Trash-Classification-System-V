"""Color histogram and channel statistics."""

import cv2
import numpy as np


def normalize_histogram(hist):
    hist = cv2.normalize(hist, hist).flatten()
    return hist.astype(np.float32)


def extract_channel_statistics(cropped, mask):
    hsv = cv2.cvtColor(cropped, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(cropped, cv2.COLOR_BGR2LAB)

    mask_bool = mask > 0

    if np.sum(mask_bool) < 80:
        mask_bool = np.ones(mask.shape, dtype=bool)

    spaces = [
        (cropped.astype(np.float32), [255.0, 255.0, 255.0]),
        (hsv.astype(np.float32), [180.0, 255.0, 255.0]),
        (lab.astype(np.float32), [255.0, 255.0, 255.0]),
    ]

    stats = []

    for space, scales in spaces:
        for channel_index, scale in enumerate(scales):
            values = space[:, :, channel_index][mask_bool] / scale

            stats.extend(
                [
                    float(np.mean(values)),
                    float(np.std(values)),
                    float(np.percentile(values, 25)),
                    float(np.percentile(values, 75)),
                ]
            )

    return np.array(stats, dtype=np.float32)


def extract_color_histogram(cropped, mask):
    hsv = cv2.cvtColor(cropped, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(cropped, cv2.COLOR_BGR2LAB)

    if np.sum(mask > 0) < 80:
        mask = None

    hsv_h = cv2.calcHist([hsv], [0], mask, [32], [0, 180])
    hsv_s = cv2.calcHist([hsv], [1], mask, [32], [0, 256])
    hsv_v = cv2.calcHist([hsv], [2], mask, [32], [0, 256])

    hsv_h = normalize_histogram(hsv_h)
    hsv_s = normalize_histogram(hsv_s)
    hsv_v = normalize_histogram(hsv_v)

    lab_l = cv2.calcHist([lab], [0], mask, [16], [0, 256])
    lab_a = cv2.calcHist([lab], [1], mask, [16], [0, 256])
    lab_b = cv2.calcHist([lab], [2], mask, [16], [0, 256])

    lab_l = normalize_histogram(lab_l)
    lab_a = normalize_histogram(lab_a)
    lab_b = normalize_histogram(lab_b)

    h, w = hsv.shape[:2]

    regions = [hsv[: h // 2, :], hsv[h // 2 :, :], hsv[:, : w // 2], hsv[:, w // 2 :]]

    spatial_features = []

    for region in regions:
        region_h = cv2.calcHist([region], [0], None, [12], [0, 180])
        region_s = cv2.calcHist([region], [1], None, [12], [0, 256])
        region_v = cv2.calcHist([region], [2], None, [12], [0, 256])

        region_h = normalize_histogram(region_h)
        region_s = normalize_histogram(region_s)
        region_v = normalize_histogram(region_v)

        spatial_features.extend(region_h)
        spatial_features.extend(region_s)
        spatial_features.extend(region_v)

    features = np.concatenate(
        [
            hsv_h,
            hsv_s,
            hsv_v,
            lab_l,
            lab_a,
            lab_b,
            np.array(spatial_features, dtype=np.float32),
            extract_channel_statistics(cropped, mask),
        ]
    )

    return features.astype(np.float32)
