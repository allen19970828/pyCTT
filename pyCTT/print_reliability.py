def print_reliability(x: dict):
    """
    Python implementation of print.reliability from R CTT package.
    Formats and prints the summary of a reliability analysis.
    """
    print("\n" + "="*35)
    print(" SCALE RELIABILITY ANALYSIS ")
    print("="*35)
    
    # Access keys based on common CTT reliability output
    n_items = x.get('nItem', 'N/A')
    n_examinees = x.get('nPerson', 'N/A')
    alpha = x.get('alpha', 0.0)
    
    print(f" Number of Items     : {n_items}")
    print(f" Number of Examinees : {n_examinees}")
    
    if isinstance(alpha, (int, float)):
        print(f" Coefficient Alpha   : {alpha:.3f}")
    else:
        print(f" Coefficient Alpha   : {alpha}")
        
    print("="*35 + "\n")
    
    return x

if __name__ == "__main__":
    # Test case
    sample_rel = {
        'nItem': 12,
        'nPerson': 850,
        'alpha': 0.84567
    }
    print_reliability(sample_rel)
