"""Historical combined features for the Stage 4 XGBoost baseline."""

import cv2
import numpy as np

from .preprocessing import IMAGE_SIZE, preprocess_image
from .texture import extract_hog_features, extract_lbp_features
from .color import extract_color_histogram
from .shape import extract_shape_features, extract_object_cues


def extract_features_from_image(image):
    cropped, mask = preprocess_image(image)

    hog_features = extract_hog_features(cropped)
    color_features = extract_color_histogram(cropped, mask)
    lbp_features = extract_lbp_features(cropped)
    shape_features = extract_shape_features(cropped, mask)

    combined = np.concatenate(
        [hog_features, color_features, lbp_features, shape_features]
    )

    return combined.astype(np.float32)


def extract_features_from_path(image_path):
    image = cv2.imread(image_path)

    if image is None:
        return None

    return extract_features_from_image(image)
