from pathlib import Path
import yaml

def load_config(path):
    with Path(path).open('r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    required = ['image_folder','output_folder','dapi_suffix','edu_suffix','control_filenames','nucleus','organoid']
    missing = [k for k in required if k not in cfg]
    if missing:
        raise ValueError(f'Missing required config keys: {missing}')
    return cfg
