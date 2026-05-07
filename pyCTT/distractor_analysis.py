import pandas as pd
import numpy as np
from typing import Union, List, Optional, Dict

def distractor_analysis(items: pd.DataFrame, 
                        key: Union[List, np.ndarray, str], 
                        scores: Optional[pd.Series] = None, 
                        p_table: bool = False, 
                        write_csv: Optional[str] = None) -> Dict[str, pd.DataFrame]:
    """
    Python implementation of distractor.analysis from R CTT package.
    
    Groups examinees into lower, middle, and upper groups based on total scores,
    and calculates frequency/proportion of responses for each item option.
    
    Args:
        items: DataFrame of item responses (rows=students, cols=items).
        key: Correct answer key (list/array of length n_items, or single string).
        scores: Total scores for each student. If None, calculated automatically.
        p_table: If True, return proportions instead of counts.
        write_csv: Optional file path to save the results.
        
    Returns:
        A dictionary where keys are item names and values are DataFrames of analysis.
    """
    items = items.copy()
    n_items = items.shape[1]
    
    # Handle single string key
    if isinstance(key, str):
        key = [key] * n_items
        
    # 1. Scoring (if scores not provided)
    if scores is None:
        # Simple scoring: check if response matches key
        scored = (items.values == np.array(key))
        scores = pd.Series(scored.sum(axis=1), index=items.index)

    # 2. Score Level Grouping
    # Use quantiles (1/3, 2/3) to create three groups: lower, middle, upper
    try:
        score_level = pd.qcut(scores, q=[0, 1/3, 2/3, 1], 
                             labels=['lower', 'middle', 'upper'], 
                             duplicates='drop')
    except ValueError:
        # Fallback if quantiles are not unique (e.g. many ties)
        score_level = pd.cut(scores, bins=3, labels=['lower', 'middle', 'upper'])

    # 3. Analyze each item
    out = {}
    for i, col in enumerate(items.columns):
        item_data = items[col].astype(str)
        correct_ans = str(key[i])
        
        # Cross-tabulate responses by score levels
        tab = pd.crosstab(item_data, score_level, dropna=False)
        
        # Ensure all columns exist
        for lvl in ['lower', 'middle', 'upper']:
            if lvl not in tab.columns:
                tab[lvl] = 0
        
        tab = tab[['lower', 'middle', 'upper']]
        
        if p_table:
            # Proportion table (by column/level)
            tab = tab.div(tab.sum(axis=0), axis=1).fillna(0).round(3)
            
        # Add asterisk to the correct response index
        new_index = [f"*{idx}" if str(idx) == correct_ans else f" {idx}" for idx in tab.index]
        tab.index = new_index
        
        out[col] = tab

    # 4. Export to CSV
    if write_csv:
        combined = []
        for name, tab in out.items():
            # Add a row for the item name
            header = pd.DataFrame([["", "", ""]], columns=['lower', 'middle', 'upper'], index=[f"Item: {name}"])
            combined.append(header)
            combined.append(tab)
            combined.append(pd.DataFrame([["", "", ""]], columns=['lower', 'middle', 'upper'], index=["---"]))
        
        pd.concat(combined).to_csv(write_csv)

    return out

if __name__ == "__main__":
    # Test
    df_test = pd.DataFrame({
        'Q1': ['A', 'A', 'B', 'C', 'A', 'A', 'B', 'A', 'C', 'A'],
        'Q2': ['B', 'B', 'B', 'B', 'A', 'C', 'B', 'B', 'B', 'B'],
    })
    key_test = ['A', 'B']
    results = distractor_analysis(df_test, key_test, p_table=True)
    for k, v in results.items():
        print(f"\nResults for {k}:")
        print(v)
