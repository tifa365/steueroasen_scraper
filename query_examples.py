#!/usr/bin/env python3
"""Example queries on the combined geojson file."""

import json
from collections import Counter
from pathlib import Path


def load_data():
    """Load the combined GeoJSON file."""
    file_path = Path("data/combined_all_companies.geojson")
    with open(file_path) as f:
        return json.load(f)


def top_addresses_by_company_count(data, limit=10):
    """Find top addresses by company count."""
    print("=== Top 10 addresses by company count ===")
    addresses = []
    for feature in data["features"]:
        props = feature["properties"]
        addresses.append((
            props["company_count"],
            props["address"],
            props["municipality_name"]
        ))

    for count, address, municipality in sorted(addresses, reverse=True)[:limit]:
        print(f"{count}\t{address}\t({municipality})")


def companies_per_municipality(data, limit=10):
    """Count companies per municipality."""
    print("\n=== Companies per municipality ===")
    municipalities = [f["properties"]["municipality_name"] for f in data["features"]]
    counter = Counter(municipalities)

    for municipality, count in counter.most_common(limit):
        print(f"{count:6d} {municipality}")


def letterbox_companies(data, threshold=20, limit=10):
    """Find addresses with many companies (letterbox companies)."""
    print(f"\n=== Find all addresses with {threshold}+ companies (letterbox companies) ===")
    count = 0
    for feature in data["features"]:
        props = feature["properties"]
        if props["company_count"] >= threshold:
            print(f"{props['company_count']} companies at {props['address']}")
            count += 1
            if count >= limit:
                break


def dax_subsidiaries(data):
    """Count unique DAX subsidiaries."""
    print("\n=== All DAX subsidiaries ===")
    dax_subs = set()
    for feature in data["features"]:
        subs = feature["properties"].get("dax_subs", [])
        if subs:
            dax_subs.update(subs)

    print(f"{len(dax_subs)} unique DAX subsidiaries found")


def main():
    """Run all example queries."""
    data = load_data()

    top_addresses_by_company_count(data)
    companies_per_municipality(data)
    letterbox_companies(data)
    dax_subsidiaries(data)


if __name__ == "__main__":
    main()
