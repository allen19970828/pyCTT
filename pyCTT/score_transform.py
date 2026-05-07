import numpy as np
from scipy.stats import rankdata, norm
from typing import Union, Dict

def score_transform(scores: Union[np.ndarray, list], 
                   mu_new: float = 0, 
                   sd_new: float = 1, 
                   normalize: bool = False) -> Dict[str, np.ndarray]:
    """
    Python implementation of score.transform from R CTT package.
    
    Transforms scores to a new scale with specified mean and SD.
    Supports standard linear transformation and area normalization.
    
    Args:
        scores: Array-like of raw scores.
        mu_new: Target mean for the transformation.
        sd_new: Target standard deviation for the transformation.
        normalize: If True, performs area normalization (non-linear).
        
    Returns:
        A dictionary with 'new_scores' and 'p_scores' (percentiles).
    """
    scores = np.array(scores).astype(float)
    n = len(scores)
    
    # 1. Calculate Percentiles
    # R logic: trunc(rank(scores))/length(scores)
    # We use rankdata with method='max' to match the cumulative distribution logic
    ranks = rankdata(scores, method='max')
    percentiles = ranks / n
    
    # 2. Transformation Logic
    if normalize:
        # Area Normalization: Map percentiles to normal distribution quantiles
        # Adjust percentiles to avoid +/- infinity at 0 or 1
        adj_p = np.clip(percentiles, 1/(2*n), 1 - 1/(2*n))
        scores_std = norm.ppf(adj_p)
    else:
        # Linear Transformation: Standard Z-score
        mu_old = np.nanmean(scores)
        sd_old = np.nanstd(scores, ddof=1)
        if sd_old == 0:
            scores_std = np.zeros_like(scores)
        else:
            scores_std = (scores - mu_old) / sd_old
            
    # 3. Rescale to Target mu and sd
    scores_new = (scores_std * sd_new) + mu_new
    
    return {
        "new_scores": scores_new,
        "p_scores": percentiles
    }

if __name__ == "__main__":
    # Example: Transform to T-scores (Mean=50, SD=10)
    data = [10, 20, 20, 30, 40]
    result = score_transform(data, mu_new=50, sd_new=10)
    print(f"Raw: {data}")
    print(f"T-scores: {result['new_scores']}")
    print(f"Percentiles: {result['p_scores']}")
