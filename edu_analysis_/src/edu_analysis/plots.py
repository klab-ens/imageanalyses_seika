from pathlib import Path
import matplotlib.pyplot as plt

def make_summary_plot(df, output_path, value_col='percent_edu_positive'):
    ordered_groups = [g for g in df['group'].dropna().unique().tolist() if g != 'Unknown']
    if not ordered_groups:
        ordered_groups = sorted(df['group'].dropna().unique().tolist())
    fig, ax = plt.subplots(figsize=(10, 6))
    group_data = [df.loc[df['group'] == g, value_col].dropna().values for g in ordered_groups]
    ax.boxplot(group_data, labels=ordered_groups, showfliers=True)
    ax.set_ylabel(value_col.replace('_', ' '))
    ax.set_xlabel('Group')
    ax.set_title('EdU summary by group')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close(fig)
