# Find businesses that need a new website, in Python

Search Google Maps for a trade or shop in a city and get back the businesses with no website, a broken or expired site, or an outdated one, each with a 0 to 100 opportunity score and the reasons in plain English. Built for web designers, freelancers and small agencies who want a short list of local prospects instead of clicking through map results.

```
$ python web_leads.py plumber roofer --location "Detroit, MI" --show 3
13 leads -> web_leads.csv

    4  website: none
    3  website: social_only
    3  website: unreachable
    2  website: ok
    1  website: parked

   95  PS Plumbing Services LLC  (Plumber, 95 reviews)
       - No website listed on Google Maps
       - Active business: 95 Google reviews at 4.5 stars
   95  Motown Underground  (Plumber, 37 reviews)
       - No website listed on Google Maps
       - Active business: 37 Google reviews at 4.9 stars
   95  Windsor Plumbing & Eel  (Plumber, 584 reviews)
       - No website listed on Google Maps
       - Active business: 584 Google reviews at 5 stars
```
(Real rows from 2026-12-15, replayed through this script by the offline test in `tests/`. The sample file [`examples/sample_rows.json`](examples/sample_rows.json) keeps 13 of 47 leads from a Detroit search for plumbers, roofers and hair salons, with phone and email fields blanked so a public repo does not republish contact details. The rows came from running the actor's own source code locally; the Apify actor itself was not run. Output above is for those 13 rows.)

> **Disclosure:** I build and maintain the Apify actor this script calls, [Website Redesign Leads](https://apify.com/transparent_meteorite/website-redesign-leads?fpr=rnmakg). It is a paid, pay-per-result actor, and links to Apify in this README carry my referral code. The script itself is MIT licensed.

## Is there a free way?

Yes, by hand: search Google Maps for the trade, open each result, and check the website link and the site itself. That works for ten businesses. The actor does the same for up to 120 results per search and adds checks you would otherwise do tab by tab: does the site load, is the HTTPS certificate valid, is there a mobile viewport tag, what year is the copyright, is there a contact form, which site builder is it, and is the "website" only a Facebook or booking-app page.

## Quick start

1. Create a free Apify account ([apify.com](https://apify.com/?fpr=rnmakg)). The free plan includes monthly platform credit.
2. Copy your API token from **Console > Settings > API & Integrations**.
3. Run:

```bash
git clone https://github.com/Mamoo85/web-design-leads-python
cd web-design-leads-python
pip install -r requirements.txt
export APIFY_TOKEN=your_token          # PowerShell: $env:APIFY_TOKEN="your_token"
python web_leads.py plumber roofer --location "Detroit, MI" --max-places 40
```

## Options

| Argument or flag | Meaning | Default |
|---|---|---|
| `terms` | One or more Google Maps searches, such as `plumber "hair salon"` | required |
| `--location` | City, area or ZIP. Repeat for several | none (terms searched as typed) |
| `--max-places` | Results checked per search, 1 to 120 | `20` |
| `--min-score` | 0 to 100. 40+ is warm, 70+ is hot | `40` |
| `--max-items` | Stop after this many leads, 0 = no limit (you pay per lead) | `0` |
| `--skip-no-website` | Only businesses that have a website | off |
| `--no-check-sites` | Do not visit the websites | off |
| `--only-new` | Skip businesses returned by earlier runs of the same searches | off |
| `--show` | Leads to print | `10` |
| `--csv` | Output path | `web_leads.csv` |

They map to the actor's `searchTerms`, `locations`, `maxPlacesPerSearch`, `minScore`, `maxItems`, `includeNoWebsite`, `checkWebsites` and `onlyNew` inputs.

## Output columns

`name, opportunityScore, leadTier, websiteStatus, reasons, category, phone, website, rating, reviewsCount, mapsUrl, searchString, searchLocation, builder, sslValid, mobileViewport, hasContactForm`

The actor returns more fields (address, coordinates, copyright year, page title and meta description checks, emails found on the site, social links). `websiteStatus` is one of `none`, `unreachable`, `parked`, `social_only` or `ok`. `reasons` is a list in plain English, so a row reads like a pitch note.

## Limits

- Scores are a rule of thumb for how much a business probably needs a site, not a verdict on its quality. A business with no website can be a good prospect or a retiree who closed up; check the listing.
- Only leads at or above `--min-score` are returned (and charged). The Detroit run behind the sample checked 118 businesses and returned 47.
- In that run, 32 of 47 leads had no website at all, and most of the rest were unreachable sites. Weak-but-working sites score lower, so they are the minority of leads.
- Phone and website come from the business's own Google listing. Many small businesses list a mobile number, so check the rules for calling or texting a number you did not get consent for (TCPA, CAN-SPAM and state rules) before outreach.
- Google Maps results change by day and by where the search runs from.

## Tests

`python -m unittest discover -s tests -v` runs the script against a fake Apify client that returns the real rows in `examples/sample_rows.json`. It checks both the apify-client 1.x/2.x and 3.x return types, that every input field sent exists in the actor's input schema, and that every CSV column exists in the rows. It does not call Apify.

## Related

- [Website Redesign Leads on Apify](https://apify.com/transparent_meteorite/website-redesign-leads?fpr=rnmakg)
- Tutorial: [Find local businesses without a website with Python](https://mamoo85.github.io/open-data-actors/articles/find-businesses-without-websites-python.html)

Questions or a field you need? Open an issue here.
