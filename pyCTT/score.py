import pandas as pd
import numpy as np
from typing import Union, List, Optional, Dict

from .reliability import reliability

def score(items: pd.DataFrame, 
          key: Optional[Union[List, np.ndarray]] = None, 
          output_scored: bool = False, 
          ID: Optional[List] = None, 
          rel: bool = False, 
          multi_key_sep: str = "none", 
          multi_key_score: List[str] = ["or", "poly"]) -> Dict:
    """
    Python implementation of score from R CTT package.
    
    Scores item responses and optionally calculates reliability.
    
    Args:
        items: DataFrame of item responses.
        key: Answer key. If None, assumes items are already scored.
        output_scored: If True, returns the scored item matrix.
        ID: Optional list of examinee IDs.
        rel: If True, performs reliability analysis on scored data.
        multi_key_sep: Separator for multiple keys/responses.
        multi_key_score: Scoring logic for multi-key items ['or'|'and', 'poly'|'dich'].
        
    Returns:
        A dictionary with 'score' (total scores) and optional 'reliability', 'scored'.
    """
    df = items.copy()
    
    # 1. ID Handling
    if ID is not None:
        id_series = pd.Series(ID)
        counts = id_series.value_counts()
        if (counts > 1).any():
            print("Warning: Duplicate ID exists; duplicate IDs have been renamed.")
            # Replicate R's renaming logic: suffix with position
            for d in counts[counts > 1].index:
                mask = (id_series == d)
                positions = np.where(mask)[0]
                for i, pos in enumerate(positions):
                    id_series.iloc[pos] = f"{d}/{pos+1}"
        df.index = id_series

    # 2. Scoring Logic
    if key is None:
        print("Warning: No key provided, assuming pre-scored data.")
        scored = df.apply(pd.to_numeric, errors='coerce').fillna(0)
    else:
        key = np.array(key)
        if len(key) != df.shape[1]:
            raise ValueError(f"Key length ({len(key)}) must match number of items ({df.shape[1]}).")
            
        if multi_key_sep == "none":
            # Standard single-key scoring (Vectorized)
            scored_data = (df.values == key).astype(int)
            scored = pd.DataFrame(scored_data, index=df.index, columns=df.columns)
        else:
            # Advanced multi-key scoring
            m_type = multi_key_score[0].lower()
            m_scale = multi_key_score[1].lower()
            
            scored_data = np.zeros(df.shape)
            for col_idx, col_name in enumerate(df.columns):
                target_keys = set(str(key[col_idx]).split(multi_key_sep))
                
                def _score_val(val):
                    if pd.isna(val): return 0
                    resp_set = set(str(val).split(multi_key_sep))
                    matches = resp_set.intersection(target_keys)
                    
                    if m_type == "or":
                        if m_scale == "poly":
                            return len(matches)
                        else: # dich
                            return 1 if len(matches) > 0 else 0
                    else: # and
                        is_match = (resp_set == target_keys)
                        if m_scale == "poly":
                            return len(target_keys) if is_match else 0
                        else: # dich
                            return 1 if is_match else 0
                            
                scored_data[:, col_idx] = df[col_name].apply(_score_val)
            
            scored = pd.DataFrame(scored_data, index=df.index, columns=df.columns)

    # 3. Aggregation
    total_scores = scored.sum(axis=1)
    # R uses "P1", "P2"... for score names if missing ID, but pandas Series maintains index
    
    out = {"score": total_scores}
    
    # 4. Integrated Reliability
    if rel and reliability:
        out["reliability"] = reliability(scored)
        
    if output_scored:
        out["scored"] = scored
        
    return out

if __name__ == "__main__":
    # Quick Test
    data = pd.DataFrame({
        'Q1': ['A', 'B', 'A', 'C'],
        'Q2': ['B', 'B', 'A', 'B']
    })
    res = score(data, key=['A', 'B'], ID=['S1', 'S2', 'S1', 'S4'], output_scored=True)
    print("Scored Matrix (with renamed IDs):")
    print(res['scored'])
    print("\nTotal Scores:")
    print(res['score'])
