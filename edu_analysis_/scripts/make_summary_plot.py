import argparse
from pathlib import Path
import pandas as pd
from edu_analysis.config import load_config
from edu_analysis.plots import make_summary_plot

def main():
    parser = argparse.ArgumentParser(description='Create a simple EdU summary plot from analysis output.')
    parser.add_argument('--config', required=True, help='Path to YAML config file')
    parser.add_argument('--input', required=True, help='CSV created by the analysis pipeline')
    parser.add_argument('--output', default=None, help='Optional output PNG path')
    args = parser.parse_args()
    cfg = load_config(args.config)
    df = pd.read_csv(args.input)
    output = args.output or str(Path(cfg['output_folder']) / 'summary_plot.png')
    make_summary_plot(df, output)
    print(f'Saved plot to {output}')

if __name__ == '__main__':
    main()
