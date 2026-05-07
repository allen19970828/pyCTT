import pandas as pd
import numpy as np
import pingouin as pg
from typing import Optional, Dict, Union
from .polyserial import polyserial

def reliability(items: pd.DataFrame, 
                itemal: bool = True, 
                na_delete: bool = True, 
                ml: bool = True) -> Dict:
    """
    Python implementation of reliability from R CTT package.
    
    Calculates overall scale reliability and optional item-level analysis.
    
    Args:
        items: DataFrame of item responses.
        itemal: If True, returns item-level statistics.
        na_delete: If True, drops rows with NaNs.
        ml: If True, uses Maximum Likelihood for polyserial correlation.
        
    Returns:
        A dictionary containing reliability metrics.
    """
    # 1. Preprocessing
    df = items.copy()
    if not na_delete:
        df = df.fillna(0)
    else:
        df = df.dropna()
        
    if df.empty:
        raise ValueError("Data is empty after cleaning.")

    # Coerce to numeric
    df = df.apply(pd.to_numeric, errors='coerce')
    
    n_items = df.shape[1]
    n_person = df.shape[0]
    
    # 2. Scale-level Metrics
    total_scores = df.sum(axis=1)
    scale_mean = total_scores.mean()
    scale_sd = total_scores.std()
    
    # Cronbach's Alpha using Pingouin
    try:
        alpha_val = pg.cronbach_alpha(data=df)[0]
    except:
        alpha_val = np.nan
        
    out = {
        "nItem": n_items,
        "nPerson": n_person,
        "alpha": alpha_val,
        "scaleMean": scale_mean,
        "scaleSD": scale_sd
    }
    
    # 3. Item-level Metrics
    if itemal:
        alpha_if_deleted = []
        p_bis = []
        bis = []
        item_means = df.mean().values
        
        for col in df.columns:
            # Score excluding this item
            other_scores = total_scores - df[col]
            
            # Point-Biserial
            if df[col].std() == 0 or other_scores.std() == 0:
                pb = np.nan
            else:
                pb = np.corrcoef(df[col], other_scores)[0, 1]
            p_bis.append(pb)
            
            # Polyserial
            try:
                b = polyserial(other_scores.values, df[col].values, ml=ml)
            except:
                b = np.nan
            bis.append(b)
            
            # Alpha if item deleted
            if n_items > 2:
                try:
                    ad = pg.cronbach_alpha(data=df.drop(columns=[col]))[0]
                except:
                    ad = np.nan
            else:
                ad = np.nan
                
            alpha_if_deleted.append(ad)
            
        out.update({
            "alphaIfDeleted": np.array(alpha_if_deleted),
            "pBis": np.array(p_bis),
            "bis": np.array(bis),
            "itemMean": item_means
        })
        
    return out

if __name__ == "__main__":
    # Test case
    test_df = pd.DataFrame({
        'v1': [1, 1, 0, 1],
        'v2': [1, 0, 1, 1],
        'v3': [0, 1, 1, 0]
    })
    res = reliability(test_df)
    print("Reliability Summary:", {k: res[k] for k in ['nItem', 'nPerson', 'alpha']})
