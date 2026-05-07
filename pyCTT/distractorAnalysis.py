import pandas as pd
import numpy as np
from typing import Union, List, Optional, Dict

def distractor_analysis(items: pd.DataFrame, 
                        key: Union[List, np.ndarray, str], 
                        scores: Optional[pd.Series] = None, 
                        n_groups: int = 4, 
                        define_groups: Optional[List[float]] = None, 
                        multi_key_sep: str = "none",
                        p_table: bool = True, 
                        digits: Optional[int] = None,
                        csv_report: Optional[str] = None) -> Dict[str, pd.DataFrame]:
    """
    Advanced Distractor Analysis (Python implementation of distractorAnalysis.R).
    
    Args:
        items: DataFrame of item responses.
        key: Answer key (list, array, or single string).
        scores: Total scores. If None, calculated from items and key.
        n_groups: Number of groups to split examinees into (default 4).
        define_groups: Optional list of proportions for groups (should sum to 1.0).
        multi_key_sep: Separator for items with multiple correct keys.
        p_table: If True, return proportions for group columns.
        digits: Number of decimal places to round results.
        csv_report: Optional file path to save the CSV report.
    """
    items = items.copy()
    n_items = items.shape[1]
    
    if isinstance(key, str):
        key = [key] * n_items
        
    # 1. Automatic Scoring
    if scores is None:
        scored_df = pd.DataFrame(index=items.index)
        for i, col in enumerate(items.columns):
            if multi_key_sep == "none":
                scored_df[col] = (items[col].astype(str) == str(key[i])).astype(int)
            else:
                correct_keys = set(str(key[i]).split(multi_key_sep))
                scored_df[col] = items[col].apply(lambda x: 1 if any(k in str(x).split(multi_key_sep) for k in correct_keys) else 0)
        scores = scored_df.sum(axis=1)
    else:
        # Ensure scores is a Series
        if isinstance(scores, pd.DataFrame):
            scores = scores.iloc[:, 0]

    # 2. Grouping Logic
    if define_groups:
        quantiles = [0] + list(np.cumsum(define_groups))
        quantiles[-1] = 1.0
    else:
        quantiles = np.linspace(0, 1, n_groups + 1)

    labels = []
    for i in range(len(quantiles) - 1):
        if i == 0: labels.append("lower")
        elif i == len(quantiles) - 2: labels.append("upper")
        else: labels.append(f"mid{int(quantiles[i+1]*100)}")

    try:
        score_level = pd.qcut(scores, q=quantiles, labels=labels, duplicates='drop')
    except ValueError:
        score_level = pd.cut(scores, bins=len(labels), labels=labels)

    # 3. Analyze each item
    out = {}
    for i, col in enumerate(items.columns):
        item_responses = items[col].astype(str)
        correct_key_str = str(key[i])
        correct_keys = set(correct_key_str.split(multi_key_sep)) if multi_key_sep != "none" else {correct_key_str}
        
        # Frequency table
        tab = pd.crosstab(item_responses, score_level, dropna=False)
        for lbl in labels:
            if lbl not in tab.columns: tab[lbl] = 0
        tab = tab[labels]
        
        # Statistics
        choice_sum = tab.sum(axis=1)
        rsp_p = choice_sum / choice_sum.sum()
        
        # Point-Biserial Correlation (pBis)
        # R logic: cor(option_binary, total_score - option_binary)
        p_bis = []
        for opt in tab.index:
            if multi_key_sep == "none":
                opt_binary = (item_responses == opt).astype(int)
            else:
                opt_binary = item_responses.apply(lambda x: 1 if opt in str(x).split(multi_key_sep) else 0)
            
            if opt_binary.std() == 0:
                p_bis.append(np.nan)
            else:
                # Calculate correlation with total score (corrected)
                # Note: For simple CTT, using the full score is also common
                # Here we stick to R's logic: cor(opt_binary, scores - opt_binary)
                # But opt_binary is only part of scores if it's the CORRECT answer.
                # R code: cor(tmpItScore, scores[,1]-tmpItScore)
                r = np.corrcoef(opt_binary, scores - opt_binary)[0, 1]
                p_bis.append(r)
        
        # Proportions for groups
        group_data = tab.div(tab.sum(axis=0), axis=1).fillna(0)
        
        # Combine into summary
        frnt = pd.DataFrame({
            'correct': ["*" if idx in correct_keys else "" for idx in tab.index],
            'key': tab.index,
            'n': choice_sum.values,
            'rspP': rsp_p.values,
            'pBis': p_bis,
            'discrim': (group_data['upper'] - group_data['lower']).values
        }, index=tab.index)
        
        final_tab = pd.concat([frnt, group_data if p_table else tab], axis=1)
        
        if digits is not None:
            final_tab = final_tab.round(digits)
            
        out[col] = final_tab

    # 4. CSV Report
    if csv_report:
        report_parts = []
        for name, tab in out.items():
            header = pd.DataFrame([[name] + [""] * (tab.shape[1] - 1)], columns=tab.columns, index=["Item"])
            report_parts.append(header)
            report_parts.append(tab)
            report_parts.append(pd.DataFrame([[""] * tab.shape[1]], columns=tab.columns, index=[""]))
        pd.concat(report_parts).to_csv(csv_report)

    return out

if __name__ == "__main__":
    # Test
    df = pd.DataFrame({
        'Q1': ['A']*5 + ['B']*5 + ['C']*10,
        'Q2': ['B']*15 + ['A']*5
    })
    results = distractor_analysis(df, ['A', 'B'], n_groups=3)
    print(results['Q1'])
