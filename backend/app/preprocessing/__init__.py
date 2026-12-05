"""Preprocessing: turn allergy lab records into transaction/itemset data.

Association mining requires transactions — sets of items that co-occur.
This module converts tabular lab data (e.g. allergen panels with positive /
negative results) into one-hot encoded transaction dataframes and provides
helpers to inspect item frequencies.
"""
