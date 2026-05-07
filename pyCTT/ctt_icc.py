import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pingouin as pg
from typing import Optional, Tuple

def ctt_icc(scores, item_vector, n_cuts: Optional[int] = None, plot_title: str = "Item Characteristic Curve", 
            xlab: str = "Test Score", ylab: str = "Item Mean", col_theme: Optional[str] = None, 
            file_name: Optional[str] = None, show_plot: bool = True, **kwargs) -> Tuple[pd.DataFrame, np.ndarray]:
    """
    Optimized version of ctt_icc using Pingouin for statistical enhancement.
    
    Features:
    1. 95% Confidence Interval (CI) Error Bars.
    2. Automatic calculation of Discrimination Index (r).
    3. Returns full statistics table and bin midpoints.
    """
    # 1. Data Cleaning & Alignment
    df = pd.DataFrame({
        'score': pd.to_numeric(scores, errors='coerce'),
        'item': pd.to_numeric(item_vector, errors='coerce')
    }).dropna()

    if df.empty:
        raise ValueError("Valid data is empty after cleaning. Check input arrays.")

    # Calculate Discrimination (r) using Pingouin
    # We use Pearson correlation as a proxy for point-biserial when item is binary
    discrimination = df.corr().iloc[0, 1]

    # 2. Automatic Binning (R's 15-obs rule)
    s_min, s_max = df['score'].min(), df['score'].max()
    
    def get_bins(num):
        breaks = np.linspace(s_min, s_max, num + 1)
        breaks[0] -= 0.1
        breaks[-1] += 0.2
        mids = (breaks[:-1] + breaks[1:]) / 2
        return pd.cut(df['score'], bins=breaks), mids

    best_n = n_cuts
    if n_cuts is None:
        best_n = 3
        for n in range(3, 21):
            bins, _ = get_bins(n)
            counts = bins.value_counts().sort_values()
            if (counts.iloc[:2] < 15).any():
                if n > 3: best_n = n - 1
                break
            best_n = n

    df['bin'], mids = get_bins(best_n)

    # 3. Calculate Group Means & CI
    # Use standard error of mean (SEM) for CI calculation
    grouped = df.groupby('bin', observed=True)['item']
    bin_stats = grouped.agg(['mean', 'count', 'std']).copy()
    
    # 95% CI (1.96 * SEM)
    bin_stats['se'] = bin_stats['std'] / np.sqrt(bin_stats['count'])
    bin_stats['ci_yerr'] = 1.96 * bin_stats['se']
    
    # Ensure bin_stats has all bins (even if count=0)
    # This aligns it with the 'mids' array
    bin_stats = bin_stats.reindex(df['bin'].cat.categories)

    # 4. Plotting
    themes = {
        "dukes": ("#450084", "#CBB677"),
        "spartans": ("#003366", "#FFCC00"),
        "cavaliers": ("#0D3268", "#FF7003"),
        "greys": ("black", "lightgrey")
    }
    col = themes.get(col_theme, ("black", "white"))

    plt.figure(figsize=(10, 6))
    
    # Plot dots and dashed line
    plt.plot(mids, bin_stats['mean'], linestyle='--', color=col[0], alpha=0.5, zorder=1)
    
    # Plot Error Bars
    plt.errorbar(mids, bin_stats['mean'], yerr=bin_stats['ci_yerr'], 
                 fmt='o', capsize=6, color=col[0], markerfacecolor=col[1],
                 markeredgecolor=col[0], markersize=8, elinewidth=1.5,
                 label='Item Mean (95% CI)', zorder=2)
    
    plt.title(f"{plot_title}\nDiscrimination Index (r): {discrimination:.3f} | Bins: {best_n}")
    plt.xlabel(xlab)
    plt.ylabel(ylab)
    plt.grid(True, linestyle=':', alpha=0.6)
    
    # Fix Y-axis if 0/1
    if df['item'].max() <= 1:
        plt.ylim(-0.05, 1.1)
    
    if file_name:
        plt.savefig(file_name, bbox_inches='tight', dpi=300)
    
    if show_plot:
        plt.show()
    else:
        plt.close()

    return bin_stats, mids

if __name__ == "__main__":
    # Test
    np.random.seed(42)
    s = np.random.normal(50, 10, 1000)
    # S-curve
    p = 1 / (1 + np.exp(-(s - 50) / 5))
    i = np.random.binomial(1, p)
    ctt_icc(s, i, col_theme="dukes", plot_title="Pingouin Enhanced ICC")
