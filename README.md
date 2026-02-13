# Business Finder CLI

Find local businesses that don't have websites using the Google Places API. The tool searches for businesses by category and location, checks whether each business has a working website, and exports the results to a CSV file — useful for web designers, marketers, and agencies looking for potential clients.

## Prerequisites

- Python 3.11+
- A Google Places API key (see below)

## Getting a Google Places API Key

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Navigate to **APIs & Services > Library**
4. Search for **Places API (New)** and click **Enable**
5. Go to **APIs & Services > Credentials**
6. Click **Create Credentials > API Key**
7. Copy the key — you'll need it in the next step
8. Go to **Billing** and set up a billing account if you haven't already. Google provides a **$200/month free credit** which is more than enough for typical usage

## Installation

```bash
pip install requests python-dotenv
```

## Configuration

Copy the example environment file and add your API key:

```bash
cp .env.example .env
```

Edit `.env` and replace `your_key_here` with your actual Google Places API key:

```
GOOGLE_PLACES_API_KEY=AIzaSy...your_actual_key
```

## Usage

```bash
python business_finder.py --category "plumber" --location "Atlanta, GA"
```

### Options

| Flag | Required | Default | Description |
|------|----------|---------|-------------|
| `--category` | Yes | — | Type of business (e.g. "plumber", "barber") |
| `--location` | Yes | — | City or area (e.g. "Atlanta, GA") |
| `--radius` | No | 25 | Search radius in miles |
| `--output` | No | `.` (current dir) | Output directory for the CSV |

### Examples

```bash
# Search for barbers in Brooklyn
python business_finder.py --category "barber" --location "Brooklyn, NY"

# Search for landscapers within 10 miles of Denver
python business_finder.py --category "landscaper" --location "Denver, CO" --radius 10

# Save results to a specific folder
python business_finder.py --category "dentist" --location "Austin, TX" --output ./results

# Search for restaurants in a small town
python business_finder.py --category "restaurant" --location "Savannah, GA" --radius 5
```

## Example Output

The tool generates a CSV file named like `businesses_plumber_atlanta__ga_20250115_143022.csv`:

| Business Name | Phone Number | Address | Google Rating | Total Reviews | Website URL | Website Status | Google Maps Link | Category Searched | Date Found |
|---|---|---|---|---|---|---|---|---|---|
| Joe's Plumbing | (404) 555-0123 | 123 Main St, Atlanta, GA 30301 | 4.5 | 87 | | No Website | https://maps.google.com/... | plumber | 2025-01-15 |
| Quick Fix Plumbing | (404) 555-0456 | 456 Oak Ave, Atlanta, GA 30302 | 4.2 | 43 | http://quickfixplumb.com | Dead/Broken | https://maps.google.com/... | plumber | 2025-01-15 |
| Atlanta Pro Plumbing | (404) 555-0789 | 789 Elm St, Atlanta, GA 30303 | 4.8 | 215 | https://atlantaproplumbing.com | Live | https://maps.google.com/... | plumber | 2025-01-15 |

## How It Works

1. **Search** — Queries the Google Places API Text Search endpoint for businesses matching your category and location
2. **Paginate** — Follows `nextPageToken` to retrieve all available results (not just the first 20)
3. **Check websites** — For each business with a website URL, sends an HTTP request to verify the site loads. Detects dead links, parked domains, redirect loops, SSL errors, and timeouts
4. **Export** — Writes all results to a timestamped CSV file

## Website Status Categories

| Status | Meaning |
|--------|---------|
| **No Website** | No website URL listed on Google |
| **Dead/Broken** | URL returns an error, times out, has SSL issues, redirect loops, or is a parked/for-sale domain |
| **Live** | Website loads successfully and appears to be a real site |

## API Costs

Google Places API pricing (pay-as-you-go with $200/month free credit):

| Endpoint | Cost per request |
|----------|-----------------|
| Text Search | $0.04 |
| Place Details | $0.017 |

The **$200/month free credit** covers approximately:
- ~5,000 Text Search requests, or
- ~11,700 Place Details requests

This tool uses only the Text Search endpoint with field masks to minimize cost. A typical search returning 60 results uses 3 API calls (3 pages of 20), costing about $0.12.

## Troubleshooting

- **"GOOGLE_PLACES_API_KEY not found"** — Make sure you created a `.env` file with your API key. See `.env.example` for the format.
- **API returns 403** — Your API key may not have the Places API (New) enabled, or billing is not set up on your Google Cloud project.
- **No results found** — Try a broader search term or larger radius. Some categories return more results than others.
- **All websites show as Dead/Broken** — Check your internet connection. The tool needs outbound HTTP access to check each URL.
