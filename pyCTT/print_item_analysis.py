def print_item_analysis(x: dict):
    """
    Python implementation of print.itemAnalysis from R CTT package.
    Formats and prints the summary of an item analysis.
    """
    print("\n" + "-"*35)
    print(" CLASSICAL TEST THEORY ANALYSIS ")
    print("-"*35)
    
    # Access keys based on the dictionary returned by item_analysis.py
    n_items = x.get('nItem', 'N/A')
    n_examinees = x.get('nPerson', 'N/A')
    alpha = x.get('alpha', 0.0)
    scale_mean = x.get('scaleMean', 'N/A')
    scale_sd = x.get('scaleSD', 'N/A')
    
    print(f" Number of Items     : {n_items}")
    print(f" Number of Examinees : {n_examinees}")
    print(f" Coefficient Alpha   : {alpha:.3f}" if isinstance(alpha, (int, float)) else f" Coefficient Alpha   : {alpha}")
    
    if scale_mean != 'N/A':
        print(f" Scale Mean          : {scale_mean:.3f}" if isinstance(scale_mean, (int, float)) else f" Scale Mean          : {scale_mean}")
    if scale_sd != 'N/A':
        print(f" Scale SD            : {scale_sd:.3f}" if isinstance(scale_sd, (int, float)) else f" Scale SD            : {scale_sd}")
        
    print("-"*35 + "\n")
    
    return x

if __name__ == "__main__":
    # Test example
    test_result = {
        'nItem': 20,
        'nPerson': 1000,
        'alpha': 0.789123,
        'scaleMean': 14.5,
        'scaleSD': 3.2
    }
    print_item_analysis(test_result)
