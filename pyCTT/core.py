import pandas as pd
from typing import List, Optional, Dict
from .score import score
from .item_analysis import item_analysis
from .distractorAnalysis import distractor_analysis
from .ctt_icc import ctt_icc

class pyCTT:
    """
    Unified class for Classical Test Theory analysis.
    This class acts as a wrapper, delegating calculations to specialized modules.
    """
    def __init__(self, data: pd.DataFrame, key: Optional[List] = None, ID: Optional[List] = None):
        self.raw_data = data
        self.key = key
        self.ID = ID
        
        # Use score module for initial processing
        self._scoring = score(data, key=key, ID=ID, output_scored=True)
        self.scores = self._scoring['score']
        self.scored_data = self._scoring['scored']

    def item_analysis(self, hard_flag=0.3, easy_flag=0.8, pbis_flag=0.2) -> Dict:
        """Delegates to item_analysis module."""
        return item_analysis(self.scored_data, hard_flag, easy_flag, pbis_flag)

    def distractor_analysis(self, n_groups=4) -> Dict[str, pd.DataFrame]:
        """Delegates to distractorAnalysis module."""
        return distractor_analysis(self.raw_data, self.key, scores=self.scores, n_groups=n_groups)

    def plot_icc(self, item_name: str):
        """Delegates to ctt_icc module."""
        return ctt_icc(self.scored_data[item_name], self.scores, title=f"ICC for {item_name}")

    def summary(self):
        """Generates analysis and delegates to print_item_analysis module."""
        res = self.item_analysis()
        from .print_item_analysis import print_item_analysis
        return print_item_analysis(res)
