from pathlib import Path
import json
from skimage import io

def iter_dapi_files(image_folder, dapi_suffix):
    yield from sorted(Path(image_folder).glob(f'*{dapi_suffix}'))

def paired_paths(dapi_path, dapi_suffix, edu_suffix):
    dapi_path = Path(dapi_path)
    base_name = dapi_path.name.replace(dapi_suffix, '')
    edu_path = dapi_path.with_name(base_name + edu_suffix)
    return dapi_path, edu_path, base_name

def read_image(path):
    return io.imread(str(path))

def ensure_dir(path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path

def write_json(data, path):
    with Path(path).open('w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
