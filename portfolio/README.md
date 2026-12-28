# Building the portfolio

The site runs on GitHub Pages from the docs folder. Pages and structured search metadata are rendered ahead of time. The project directory and demand chart run locally in the browser. Each study has its own independent analysis and release checks.

## Local checks

Run these commands at the repository root with Python 3.10 or newer.

```sh
python portfolio/build.py
python check_site.py
git diff --exit-code -- docs
```

Use a local HTTP server to check media playback and embedded dashboards. Review the narrow layout, the four summer peaks, discipline and tool filters, every case dashboard and the order scope selector in the ecommerce case. Confirm that the reset button restores all 17 projects.

## Updating an analysis

1. Run the source repository's documented checks. Review its dashboard for private data, network dependencies and unverified claims before copying it into the matching public dashboard file.
2. Record the reviewed repository commit and SHA-256 digest in [the release manifest](../projects/sources.json). Compare the copied file byte for byte with that commit.
3. Update the [case catalog](catalog.py), [walkthrough transcript](scenarios.json), video and poster. Refresh the corresponding profile chart and project thumbnail if the measures changed. The six featured projects follow the order of the manifest and profile. The remaining entries keep their original dashboard addresses.
4. Regenerate pages, check the site and review the diff. The homepage peaks are daily maxima from the [California ISO analysis](https://github.com/Galilio1208/Energy-Demand-Optimization-Analytics/blob/main/outputs/daily_decisions.csv), using one policy to avoid duplicated dates.

## Sharing preview

After changing the project count or the California demand series, run `python portfolio/preview.py` with Playwright and Chromium installed. Set `CHROMIUM_PATH` if using a system browser. Inspect the card and include the updated PNG with the site.

## Optional publishing settings

The public site runs without analytics, external fonts or BI sign-ins. Use **settings.json** only for public identifiers. Never store access tokens here.

- **embeds** maps a case slug to an approved, public HTTPS embed URL from Power BI or Tableau Public. An embedded native view supplements the offline version. Use public aggregate data only. Power BI reports protected by row-level security belong in a separate authenticated workspace.
- **goatcounter** can contain the site code of an authorized analytics account once its privacy and disclosure requirements are met. Leave it null to disable collection.

Rebuild after editing the settings. Confirm the intended viewer can open the report and that no protected data is exposed. Analytics services and domain settings are managed separately from this repository.

The self-hosted Newsreader, Manrope and IBM Plex Sans fonts are distributed with their respective SIL Open Font License files in docs/assets.

## Hiring research

The [dated role sample](../docs/assets/hiring-sample.csv) stores posting URLs, title, employer, date metadata and one flag per term group. The [collector](hiring.py) applies title filters, removes duplicate titles within an employer, then searches each retained description. It does not save the body text in the public snapshot.

Run `python portfolio/hiring.py --output fresh-roles.csv` to collect a new sample from the same boards. Review flagged examples, posting availability, group totals and title matches before updating any claims. A later collection will differ as jobs change. The published note builds offline from the reviewed snapshot. Check every role filter and the role list against the CSV after a change.
