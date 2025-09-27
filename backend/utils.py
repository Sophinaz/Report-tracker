import pandas as pd
import os
import math
import json

# Normalizes column names and attempts to find expected fields.
EXPECTED = {
    'facility id': ['facility id', 'facility_id', 'id', 'facilityid', 'facility-id', 'facility_id'],
    'group': ['group', 'group_name', 'groupname', 'group-name', 'team', 'team_name'],
    'spot': ['spot', 'facility', 'facility name', 'facilityname', 'facility-name', 'location', 'venue'],
    'price': ['price', 'pricing', 'cost', 'rate'],
    'lowest_price': ['lowest price', 'lowest_price', 'lowestprice', 'lowest-price', 'min price', 'min_price'],
    'sold': ['sold', 'sold_count', 'soldcount', 'sold-count', 'purchased', 'booked'],
    'left': ['left', 'left_count', 'leftcount', 'left-count', 'remaining', 'available'],
    'all': ['all', 'total', 'all_total', 'alltotal', 'all-total', 'capacity', 'inventory'],
    'base': ['base', 'base_price', 'baseprice', 'base-price', 'starting', 'floor']
}


def normalize_columns(df):
    # create mapping from normalized to original
    col_map = {}
    for c in df.columns:
        if isinstance(c, str):
            key = c.strip().lower().replace(' ', '').replace('_', '').replace('-', '')
        else:
            key = str(c).lower().replace(' ', '').replace('_', '').replace('-', '')
        col_map[key] = c

    normalized = {}
    for std, variants in EXPECTED.items():
        for v in variants:
            # Normalize the variant the same way
            normalized_variant = v.lower().replace(' ', '').replace('_', '').replace('-', '')
            if normalized_variant in col_map:
                normalized[std] = col_map[normalized_variant]
                break
    return normalized


def json_sanitize(value):
    """Sanitize values for JSON serialization by converting NaN to None"""
    if isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, dict):
        return {k: json_sanitize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [json_sanitize(v) for v in value]
    return value


