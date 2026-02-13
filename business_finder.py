#!/usr/bin/env python3
"""
Business Finder CLI Tool

Finds local businesses without websites using the Google Places API (New).
Categorizes each business as "No Website", "Dead/Broken Website", or "Live".
Exports results to a timestamped CSV file.
"""

import argparse
import csv
import os
import re
import sys
import time
from datetime import datetime
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MILES_TO_METERS = 1609.34
DEFAULT_RADIUS_MILES = 25
URL_CHECK_TIMEOUT = 5
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

TEXT_SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
FIELD_MASK = (
    "places.displayName,"
    "places.formattedAddress,"
    "places.nationalPhoneNumber,"
    "places.websiteUri,"
    "places.rating,"
    "places.userRatingCount,"
    "places.googleMapsUri"
)

PARKED_DOMAIN_INDICATORS = [
    "this domain is for sale",
    "parked by",
    "buy this domain",
    "domain is parked",
    "godaddy park",
    "this website is for sale",
    "domain parking",
    "hugedomains",
    "sedoparking",
    "is for sale",
    "domain may be for sale",
    "renew this domain",
    "this site is under construction",
    "future home of something",
]

CSV_COLUMNS = [
    "Business Name",
    "Phone Number",
    "Address",
    "Google Rating",
    "Total Reviews",
    "Website URL",
    "Website Status",
    "Google Maps Link",
    "Category Searched",
    "Date Found",
]

# ---------------------------------------------------------------------------
# Google Places API
# ---------------------------------------------------------------------------


def search_places(api_key: str, query: str, radius_meters: float) -> list[dict]:
    """
    Search for businesses using the Places API (New) Text Search endpoint.
    Handles pagination via nextPageToken to retrieve all available results.
    """
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": FIELD_MASK + ",nextPageToken",
    }

    all_places: list[dict] = []
    page_token = None
    page_number = 1

    while True:
        body: dict = {
            "textQuery": query,
            "locationBias": {
                "circle": {
                    "radius": radius_meters,
                },
            },
        }
        if page_token:
            body["pageToken"] = page_token

        print(f"  Fetching page {page_number} of results...")

        try:
            resp = requests.post(TEXT_SEARCH_URL, headers=headers, json=body, timeout=15)
        except requests.RequestException as exc:
            print(f"  API request failed: {exc}")
            break

        if resp.status_code != 200:
            print(f"  API error (HTTP {resp.status_code}): {resp.text[:300]}")
            break

        data = resp.json()
        places = data.get("places", [])
        all_places.extend(places)
        print(f"  Got {len(places)} results (total so far: {len(all_places)})")

        page_token = data.get("nextPageToken")
        if not page_token:
            break

        page_number += 1
        # Google requires a short delay before using a nextPageToken
        time.sleep(2)

    return all_places


# ---------------------------------------------------------------------------
# URL Health Checking
# ---------------------------------------------------------------------------


def check_website(url: str) -> str:
    """
    Check whether a URL is live, dead/broken, or a parked domain.

    Returns:
        "Live"          - site loads and is not a parked domain
        "Dead/Broken"   - connection error, timeout, SSL error, redirect loop,
                          HTTP error, or parked domain detected
    """
    try:
        resp = requests.get(
            url,
            timeout=URL_CHECK_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
            allow_redirects=True,
        )

        if resp.status_code >= 400:
            return "Dead/Broken"

        body_lower = resp.text[:10000].lower()
        for indicator in PARKED_DOMAIN_INDICATORS:
            if indicator in body_lower:
                return "Dead/Broken"

        return "Live"

    except requests.exceptions.TooManyRedirects:
        return "Dead/Broken"
    except requests.exceptions.SSLError:
        return "Dead/Broken"
    except requests.exceptions.ConnectionError:
        return "Dead/Broken"
    except requests.exceptions.Timeout:
        return "Dead/Broken"
    except requests.exceptions.RequestException:
        return "Dead/Broken"


# ---------------------------------------------------------------------------
# Business Processing
# ---------------------------------------------------------------------------


def process_places(places: list[dict], category: str) -> list[dict]:
    """
    Process raw Places API results into structured business records.
    Checks website health for businesses that have a website URL.
    """
    results: list[dict] = []
    total = len(places)
    today = datetime.now().strftime("%Y-%m-%d")

    for i, place in enumerate(places, start=1):
        name = place.get("displayName", {}).get("text", "Unknown")
        print(f"  Checking {i}/{total}: {name}...")

        website_url = place.get("websiteUri", "")
        if website_url:
            website_status = check_website(website_url)
        else:
            website_status = "No Website"

        record = {
            "Business Name": name,
            "Phone Number": place.get("nationalPhoneNumber", ""),
            "Address": place.get("formattedAddress", ""),
            "Google Rating": place.get("rating", ""),
            "Total Reviews": place.get("userRatingCount", ""),
            "Website URL": website_url,
            "Website Status": website_status,
            "Google Maps Link": place.get("googleMapsUri", ""),
            "Category Searched": category,
            "Date Found": today,
        }
        results.append(record)

    return results


# ---------------------------------------------------------------------------
# CSV Export
# ---------------------------------------------------------------------------


def export_csv(results: list[dict], output_dir: str, category: str, location: str) -> str:
    """
    Write results to a timestamped CSV file. Returns the output file path.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Build a filesystem-safe filename
    safe_category = re.sub(r"[^\w\-]", "_", category.lower())
    safe_location = re.sub(r"[^\w\-]", "_", location.lower())
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"businesses_{safe_category}_{safe_location}_{timestamp}.csv"
    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(results)

    return filepath


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------


def print_summary(results: list[dict], filepath: str) -> None:
    """Print a summary of the results."""
    total = len(results)
    no_website = sum(1 for r in results if r["Website Status"] == "No Website")
    broken = sum(1 for r in results if r["Website Status"] == "Dead/Broken")
    live = sum(1 for r in results if r["Website Status"] == "Live")

    print()
    print("=" * 60)
    print("RESULTS SUMMARY")
    print("=" * 60)
    print(f"  Total businesses found: {total}")
    print(f"  No website:             {no_website}")
    print(f"  Dead/Broken website:    {broken}")
    print(f"  Live website:           {live}")
    print(f"  Results saved to:       {filepath}")
    print("=" * 60)
    print()
    print(
        f"Found {total} businesses: {no_website} without websites, "
        f"{broken} with broken websites. Results saved to {filepath}"
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="business_finder",
        description=(
            "Find local businesses without websites using the Google Places API. "
            "Results are exported to a timestamped CSV file."
        ),
    )
    parser.add_argument(
        "--category",
        required=True,
        help='Type of business to search (e.g. "plumber", "barber", "landscaper")',
    )
    parser.add_argument(
        "--location",
        required=True,
        help='City or area to search (e.g. "Atlanta, GA")',
    )
    parser.add_argument(
        "--radius",
        type=float,
        default=DEFAULT_RADIUS_MILES,
        help=f"Search radius in miles (default: {DEFAULT_RADIUS_MILES})",
    )
    parser.add_argument(
        "--output",
        default=".",
        help="Output directory for the CSV file (default: current directory)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)

    # Load environment variables from .env
    load_dotenv()
    api_key = os.getenv("GOOGLE_PLACES_API_KEY")

    if not api_key:
        print("Error: GOOGLE_PLACES_API_KEY not found.")
        print("Create a .env file with the following line:")
        print("  GOOGLE_PLACES_API_KEY=your_key_here")
        print("See .env.example for the required format.")
        sys.exit(1)

    radius_meters = args.radius * MILES_TO_METERS
    query = f"{args.category} in {args.location}"

    print(f'Searching for "{args.category}" in {args.location} (radius: {args.radius} mi)...')
    print()

    # Step 1 - Search for places
    print("[1/3] Searching Google Places API...")
    places = search_places(api_key, query, radius_meters)

    if not places:
        print("No businesses found. Try a broader search or different category.")
        sys.exit(0)

    print(f"\nFound {len(places)} businesses. Checking websites...\n")

    # Step 2 - Check websites
    print("[2/3] Checking website status for each business...")
    results = process_places(places, args.category)

    # Step 3 - Export
    print("\n[3/3] Exporting results to CSV...")
    filepath = export_csv(results, args.output, args.category, args.location)

    # Summary
    print_summary(results, filepath)


if __name__ == "__main__":
    main()
