"""Find local businesses with no website, a broken site or an outdated site, ranked by opportunity score.

Usage
-----
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN="..."
    python web_leads.py plumber roofer --location "Detroit, MI" --max-places 40
    python web_leads.py "hair salon" --location "Austin, TX" --min-score 70 --max-items 25
    python web_leads.py dentist --location 78701 --skip-no-website     # only businesses that HAVE a site

Each row is one business from Google Maps with a 0-100 opportunity score and the plain-English
reasons behind it ("No website listed on Google Maps", "Security certificate problem (expired)",
"Copyright year 2020"). Businesses with no website score 90-95. Phone and website come from the
business's own Google listing.
"""
import argparse
import csv
import os
import sys
from collections import Counter

from apify_client import ApifyClient

ACTOR_ID = "transparent_meteorite/website-redesign-leads"
CSV_FIELDS = [
    "name", "opportunityScore", "leadTier", "websiteStatus", "reasons", "category", "phone", "website",
    "rating", "reviewsCount", "mapsUrl", "searchString", "searchLocation", "builder", "sslValid",
    "mobileViewport", "hasContactForm",
]

def run_actor(token: str, run_input: dict) -> list[dict]:
    """Start the actor, wait for it to finish, return the dataset rows.

    Works with apify-client 1.x/2.x (call() returns a dict) and 3.x (returns a model).
    """
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The actor run did not start.")
    if isinstance(run, dict):
        status, dataset_id = run.get("status"), run.get("defaultDatasetId")
    else:
        status, dataset_id = run.status, run.default_dataset_id
    status = str(getattr(status, "value", status))
    if status != "SUCCEEDED":
        sys.exit(f"The actor run ended with status {status}.")
    return list(client.dataset(dataset_id).iterate_items())


def flat(value):
    if isinstance(value, list):
        return " | ".join(str(v) for v in value)
    return value


def write_csv(path: str, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: flat(r.get(k)) for k in CSV_FIELDS})


def get_token() -> str:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # non-ASCII names on a Windows console
    token = os.getenv("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify console > Settings > API & Integrations).")
    return token


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("terms", nargs="+", help="what to search on Google Maps, e.g. plumber roofer \"hair salon\"")
    p.add_argument("--location", action="append", default=[], help="city, area or ZIP (repeat for several)")
    p.add_argument("--max-places", type=int, default=20, help="Google Maps results to check per search (1-120)")
    p.add_argument("--min-score", type=int, default=40, help="0-100; 40+ warm, 70+ hot")
    p.add_argument("--max-items", type=int, default=0, help="stop after this many leads (0 = no limit); you pay per lead")
    p.add_argument("--skip-no-website", action="store_true", help="only businesses that do have a website")
    p.add_argument("--no-check-sites", action="store_true", help="do not visit the websites (faster, fewer signals)")
    p.add_argument("--only-new", action="store_true", help="skip businesses returned by earlier runs of the same searches")
    p.add_argument("--show", type=int, default=10, help="leads to print")
    p.add_argument("--csv", default="web_leads.csv")
    a = p.parse_args()
    token = get_token()

    run_input = {
        "searchTerms": a.terms,
        "maxPlacesPerSearch": a.max_places,
        "minScore": a.min_score,
        "maxItems": a.max_items,
        "includeNoWebsite": not a.skip_no_website,
        "checkWebsites": not a.no_check_sites,
        "onlyNew": a.only_new,
    }
    if a.location:
        run_input["locations"] = a.location

    leads = run_actor(token, run_input)
    write_csv(a.csv, leads)
    print(f"{len(leads)} leads -> {a.csv}\n")

    for status, n in Counter(r.get("websiteStatus") for r in leads).most_common():
        print(f"  {n:>3}  website: {status}")
    print()
    for r in sorted(leads, key=lambda r: r.get("opportunityScore") or 0, reverse=True)[:a.show]:
        print(f"  {r.get('opportunityScore'):>3}  {r.get('name')}  ({r.get('category')}, {r.get('reviewsCount')} reviews)")
        for reason in (r.get("reasons") or [])[:2]:
            print(f"       - {reason}")


if __name__ == "__main__":
    main()
