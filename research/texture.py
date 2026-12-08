"""HOG and local-binary-pattern feature extraction."""

import cv2
import numpy as np
from skimage.feature import hog, local_binary_pattern


def extract_hog_features(cropped):
    gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gray = clahe.apply(gray)

    features = hog(
        gray,
        orientations=9,
        pixels_per_cell=(8, 8),
        cells_per_block=(2, 2),
        block_norm="L2-Hys",
        transform_sqrt=True,
        feature_vector=True,
    )

    return features.astype(np.float32)


def extract_lbp_features(cropped):
    gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)

    features = []

    for radius in [1, 2]:
        points = 8 * radius

        lbp = local_binary_pattern(gray, points, radius, method="uniform")

        hist, _ = np.histogram(
            lbp.ravel(), bins=np.arange(0, points + 3), range=(0, points + 2)
        )

        hist = hist.astype(np.float32)
        hist = hist / (hist.sum() + 1e-7)
        features.append(hist)

    return np.concatenate(features).astype(np.float32)
