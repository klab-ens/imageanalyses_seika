import numpy as np
from scipy import ndimage as ndi
from skimage import filters, measure, morphology, segmentation
from skimage.feature import peak_local_max
from skimage.restoration import rolling_ball

def segment_nuclei(dapi_channel, params):
    dapi_smooth = filters.gaussian(dapi_channel, sigma=float(params['blur_sigma']))
    background = rolling_ball(dapi_smooth, radius=int(params['rolling_ball_radius']))
    dapi_bg_sub = dapi_smooth - background
    window = int(params['sauvola_window'])
    if window % 2 == 0:
        window += 1
    thresh = filters.threshold_sauvola(dapi_bg_sub, window_size=window)
    mask = dapi_bg_sub > thresh
    mask = morphology.binary_opening(mask, morphology.disk(1))
    mask = morphology.binary_closing(mask, morphology.disk(2))
    mask = morphology.remove_small_objects(mask, min_size=int(params['min_size']))
    if bool(params.get('clear_border', True)):
        mask = segmentation.clear_border(mask)
    distance = ndi.distance_transform_edt(mask)
    fp = int(params['watershed_footprint'])
    local_maxi = peak_local_max(distance, labels=mask, footprint=np.ones((fp, fp), dtype=bool), exclude_border=False)
    markers = np.zeros_like(mask, dtype=int)
    if len(local_maxi) == 0:
        return markers
    markers[tuple(local_maxi.T)] = np.arange(1, len(local_maxi) + 1)
    return segmentation.watershed(-distance, markers, mask=mask)

def segment_organoids_from_dapi(dapi_channel, params):
    blurred = filters.gaussian(dapi_channel, sigma=float(params['blur_sigma']))
    threshold = filters.threshold_otsu(blurred)
    mask = blurred > threshold
    mask = morphology.remove_small_objects(mask, min_size=int(params['min_size']))
    return measure.label(mask)
