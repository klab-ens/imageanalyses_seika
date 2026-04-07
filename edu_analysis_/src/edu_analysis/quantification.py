import numpy as np
import pandas as pd
from skimage import filters, measure

def compute_global_edu_threshold(control_pairs, segment_nuclei_fn, nucleus_params):
    intensities = []
    for dapi_img, edu_img, _ in control_pairs:
        labeled_nuclei = segment_nuclei_fn(dapi_img, nucleus_params)
        for region in measure.regionprops(labeled_nuclei, intensity_image=edu_img):
            intensities.append(float(region.mean_intensity))
    if not intensities:
        raise ValueError('No nuclear EdU intensities extracted from control images.')
    return float(filters.threshold_otsu(np.asarray(intensities)))

def quantify_image_level(labeled_nuclei, edu_img, edu_threshold, source_file):
    props = measure.regionprops(labeled_nuclei, intensity_image=edu_img)
    total_nuclei = len(props)
    edu_positive = sum(1 for r in props if float(r.mean_intensity) > edu_threshold)
    percent = (edu_positive / total_nuclei * 100.0) if total_nuclei > 0 else 0.0
    return {'source_file': source_file, 'total_nuclei': int(total_nuclei), 'edu_positive_nuclei': int(edu_positive), 'percent_edu_positive': float(percent)}

def quantify_organoid_level(labeled_organoids, dapi_img, edu_img, segment_nuclei_fn, nucleus_params, edu_threshold, source_file):
    rows = []
    for organoid_prop in measure.regionprops(labeled_organoids):
        organoid_id = int(organoid_prop.label)
        organoid_mask = labeled_organoids == organoid_id
        dapi_within_organoid = dapi_img * organoid_mask
        labeled_nuclei = segment_nuclei_fn(dapi_within_organoid, nucleus_params)
        props = measure.regionprops(labeled_nuclei, intensity_image=edu_img)
        total_nuclei = len(props)
        edu_positive = sum(1 for r in props if float(r.mean_intensity) > edu_threshold)
        percent = (edu_positive / total_nuclei * 100.0) if total_nuclei > 0 else 0.0
        rows.append({'source_file': source_file, 'organoid_id': organoid_id, 'organoid_area_px': int(organoid_prop.area), 'total_nuclei': int(total_nuclei), 'edu_positive_nuclei': int(edu_positive), 'percent_edu_positive': float(percent)})
    organoid_df = pd.DataFrame(rows)
    image_summary = {'source_file': source_file, 'number_of_organoids': int(len(organoid_df)), 'total_nuclei': int(organoid_df['total_nuclei'].sum()) if not organoid_df.empty else 0, 'edu_positive_nuclei': int(organoid_df['edu_positive_nuclei'].sum()) if not organoid_df.empty else 0, 'mean_percent_edu_positive_per_organoid': float(organoid_df['percent_edu_positive'].mean()) if not organoid_df.empty else 0.0}
    image_summary['percent_edu_positive'] = (image_summary['edu_positive_nuclei'] / image_summary['total_nuclei'] * 100.0) if image_summary['total_nuclei'] > 0 else 0.0
    return organoid_df, image_summary
