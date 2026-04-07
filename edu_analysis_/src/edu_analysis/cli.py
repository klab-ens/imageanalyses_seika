import argparse
from .config import load_config
from .pipeline import run_image_level_pipeline, run_organoid_level_pipeline

def main():
    parser = argparse.ArgumentParser(description='EdU image analysis pipeline')
    parser.add_argument('--config', required=True, help='Path to YAML config file')
    parser.add_argument('--mode', choices=['image', 'organoid'], default='image', help='Analysis mode')
    args = parser.parse_args()
    cfg = load_config(args.config)
    metadata = run_image_level_pipeline(cfg) if args.mode == 'image' else run_organoid_level_pipeline(cfg)
    print('Analysis complete.')
    print(f"Mode: {metadata['analysis_mode']}")
    print(f"EdU threshold: {metadata['edu_threshold']:.4f}")

if __name__ == '__main__':
    main()
