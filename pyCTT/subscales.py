import pandas as pd
import numpy as np
from typing import Union, List, Optional, Dict

from .score import score

def subscales(items: pd.DataFrame, 
              scales: pd.DataFrame, 
              scale_names: Optional[List[str]] = None, 
              score_items: bool = False, 
              check_reliability: bool = False, 
              key: Optional[List] = None) -> Dict:
    """
    Python implementation of subscales from R CTT package.
    
    Organizes items into subscales and performs analysis on each.
    
    Args:
        items: DataFrame of item responses or scored items.
        scales: A binary matrix (DataFrame) where rows are items and columns are subscales.
                A value of 1 indicates the item belongs to the subscale.
        scale_names: Optional list of names for the subscales.
        score_items: If True, scores the items before grouping.
        check_reliability: If True, calculates reliability for each subscale.
        key: Answer key for scoring (required if score_items=True).
        
    Returns:
        A dictionary where keys are subscale names and values are score results.
    """
    df = items.copy()
    
    # 1. Global Scoring if requested
    if score_items:
        score_res = score(df, key=key, output_scored=True)
        df = score_res['scored']

    # 2. Determine Scale Names
    if scale_names is None:
        scale_names = list(scales.columns)
    
    n_scales = len(scale_names)
    results = {}
    
    # 3. Process each subscale
    for i in range(n_scales):
        s_name = scale_names[i]
        
        # Get items belonging to this scale (where value in column i is 1)
        # Ensure indices match
        mask = (scales.iloc[:, i] == 1)
        sub_item_names = scales.index[mask].tolist()
        
        # Filter items for this subscale
        sub_df = df[sub_item_names]
        
        # 4. Analyze Subscale
        # We assume data is already numeric/scored if it came from step 1 
        # or if items were already scored.
        sub_res = score(sub_df, 
                        key=None, 
                        rel=check_reliability, 
                        output_scored=True)
        
        results[s_name] = sub_res
        
    return results

if __name__ == "__main__":
    # Test
    it_df = pd.DataFrame(np.random.randint(0, 2, (10, 6)), columns=[f'I{i+1}' for i in range(6)])
    # 2 subscales: S1 (I1, I2, I3), S2 (I4, I5, I6)
    map_df = pd.DataFrame(0, index=it_df.columns, columns=['S1', 'S2'])
    map_df.loc[['I1', 'I2', 'I3'], 'S1'] = 1
    map_df.loc[['I4', 'I5', 'I6'], 'S2'] = 1
    
    res = subscales(it_df, map_df, check_reliability=True)
    for k, v in res.items():
        print(f"Subscale {k} items: {list(v['scored'].columns)}")
