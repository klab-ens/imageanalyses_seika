from pathlib import Path
import pandas as pd
from .io_utils import ensure_dir, iter_dapi_files, paired_paths, read_image, write_json
from .segmentation import segment_nuclei, segment_organoids_from_dapi
from .quantification import compute_global_edu_threshold, quantify_image_level, quantify_organoid_level
from .groups import assign_group

def _load_control_pairs(cfg):
    pairs = []
    image_folder = Path(cfg['image_folder'])
    for base_name in cfg['control_filenames']:
        dapi_path = image_folder / f"{base_name}{cfg['dapi_suffix']}"
        edu_path = image_folder / f"{base_name}{cfg['edu_suffix']}"
        if not dapi_path.exists() or not edu_path.exists():
            raise FileNotFoundError(f'Missing control pair for base name: {base_name}')
        pairs.append((read_image(dapi_path), read_image(edu_path), base_name))
    return pairs

def run_image_level_pipeline(cfg):
    output_dir = ensure_dir(cfg['output_folder'])
    control_pairs = _load_control_pairs(cfg)
    edu_threshold = compute_global_edu_threshold(control_pairs, segment_nuclei, cfg['nucleus'])
    rows = []
    for dapi_path in iter_dapi_files(cfg['image_folder'], cfg['dapi_suffix']):
        _, edu_path, base_name = paired_paths(dapi_path, cfg['dapi_suffix'], cfg['edu_suffix'])
        if not edu_path.exists():
            continue
        dapi_img = read_image(dapi_path)
        edu_img = read_image(edu_path)
        labeled_nuclei = segment_nuclei(dapi_img, cfg['nucleus'])
        row = quantify_image_level(labeled_nuclei, edu_img, edu_threshold, base_name)
        row['group'] = assign_group(base_name, cfg.get('group_patterns', {}))
        rows.append(row)
    image_df = pd.DataFrame(rows)
    image_df.to_csv(output_dir / 'image_level_results.csv', index=False)
    metadata = {'analysis_mode': 'image', 'edu_threshold': edu_threshold, 'nucleus_parameters': cfg['nucleus'], 'organoid_parameters': cfg['organoid'], 'image_folder': cfg['image_folder'], 'dapi_suffix': cfg['dapi_suffix'], 'edu_suffix': cfg['edu_suffix'], 'control_filenames': cfg['control_filenames'], 'n_images_analyzed': int(len(image_df))}
    write_json(metadata, output_dir / 'run_metadata.json')
    return metadata

def run_organoid_level_pipeline(cfg):
    output_dir = ensure_dir(cfg['output_folder'])
    control_pairs = _load_control_pairs(cfg)
    edu_threshold = compute_global_edu_threshold(control_pairs, segment_nuclei, cfg['nucleus'])
    organoid_rows = []
    image_rows = []
    for dapi_path in iter_dapi_files(cfg['image_folder'], cfg['dapi_suffix']):
        _, edu_path, base_name = paired_paths(dapi_path, cfg['dapi_suffix'], cfg['edu_suffix'])
        if not edu_path.exists():
            continue
        dapi_img = read_image(dapi_path)
        edu_img = read_image(edu_path)
        labeled_organoids = segment_organoids_from_dapi(dapi_img, cfg['organoid'])
        organoid_df, image_summary = quantify_organoid_level(labeled_organoids, dapi_img, edu_img, segment_nuclei, cfg['nucleus'], edu_threshold, base_name)
        if not organoid_df.empty:
            organoid_df['group'] = organoid_df['source_file'].apply(lambda x: assign_group(x, cfg.get('group_patterns', {})))
            organoid_rows.append(organoid_df)
        image_summary['group'] = assign_group(base_name, cfg.get('group_patterns', {}))
        image_rows.append(image_summary)
    all_organoids = pd.concat(organoid_rows, ignore_index=True) if organoid_rows else pd.DataFrame()
    image_df = pd.DataFrame(image_rows)
    all_organoids.to_csv(output_dir / 'organoid_level_results.csv', index=False)
    image_df.to_csv(output_dir / 'image_level_results_from_organoids.csv', index=False)
    metadata = {'analysis_mode': 'organoid', 'edu_threshold': edu_threshold, 'nucleus_parameters': cfg['nucleus'], 'organoid_parameters': cfg['organoid'], 'image_folder': cfg['image_folder'], 'dapi_suffix': cfg['dapi_suffix'], 'edu_suffix': cfg['edu_suffix'], 'control_filenames': cfg['control_filenames'], 'n_images_analyzed': int(len(image_df)), 'n_organoids_analyzed': int(len(all_organoids))}
    write_json(metadata, output_dir / 'run_metadata.json')
    return metadata
