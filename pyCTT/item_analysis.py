from .reliability import reliability

def item_analysis(items: pd.DataFrame, 
                  item_report: bool = True, 
                  na_delete: bool = True, 
                  hard_flag: Optional[float] = None, 
                  easy_flag: Optional[float] = None, 
                  pbis_flag: Optional[float] = None, 
                  flag_style: List[str] = ["X", ""]) -> Dict:
    """
    Delegated item analysis. Calls reliability module for core stats.
    """
    # 1. Delegate core calculations to reliability module
    res = reliability(items, itemal=item_report, na_delete=na_delete)
    
    if item_report:
        report_df = pd.DataFrame({
            "itemName": items.columns,
            "itemMean": res['itemMean'],
            "pBis": res['pBis'],
            "alphaIfDeleted": res['alphaIfDeleted']
        })
        
        # 2. Add Flagging logic
        if hard_flag is not None:
            report_df['hard'] = [flag_style[0] if m < hard_flag else flag_style[1] for m in report_df['itemMean']]
        if easy_flag is not None:
            report_df['easy'] = [flag_style[0] if m > easy_flag else flag_style[1] for m in report_df['itemMean']]
        if pbis_flag is not None:
            report_df['lowPBis'] = [flag_style[0] if (not np.isnan(p) and p < pbis_flag) else flag_style[1] for p in report_df['pBis']]
            
        res["itemReport"] = report_df

    return res

if __name__ == "__main__":
    # Quick Test
    test_data = pd.DataFrame({
        'i1': [1, 1, 0, 1, 0],
        'i2': [1, 1, 1, 0, 0],
        'i3': [1, 0, 0, 0, 0]
    })
    results = item_analysis(test_data, hard_flag=0.3)
    print("Scale Stats:", {k: v for k, v in results.items() if k != 'itemReport'})
    print("\nItem Report:")
    print(results['itemReport'])
