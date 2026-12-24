# Maintaining the Midnight Engineering profile

This directory contains the profile README, original illustrations and the programs that produce them. The profile works without a server or client-side scripts.

## Local setup

Use Python 3.11 or later. The programs use only the standard library. Run these commands from the directory containing README.md.

```sh
python3 -B scripts/router.py
python3 -B scripts/artwork.py
python3 -B -m unittest discover -s scripts -v
```

Edit the text directly in README.md. Keep the two activity comments in their original order. The renderer replaces only the text between them. Give any new heading a unique name and update the matching navigation links.

The circuit board is defined by `BOARD` in [router.py](scripts/router.py). Use one S, one E, dots for open cells and hashes for obstacles. After changing the board, regenerate the artwork, verify the optimal distance independently, then update the example in the README and its test. The chart renderer lives in [render.py](scripts/render.py).

## Data scope

The [collector](scripts/collect.py) calls the [GitHub GraphQL API](https://docs.github.com/en/graphql/reference/users). It asks for commit contributions grouped by repository and language sizes in [repository metadata](https://docs.github.com/en/graphql/reference/repos). It never requests repository names, code, descriptions, author addresses, commit messages, contacts or restricted contribution totals.

- **Activity** counts GitHub-attributed commit contributions from repositories with public visibility. It excludes restricted entries and covers the last 84 complete UTC dates, ending yesterday. GitHub’s profile calendar includes other contribution types. Each column in the flat calendar covers seven consecutive dates. Read down a column, then move to the next column on the right. The terrain shows the same dates in perspective, with height on a logarithmic scale. The text disclosure lists exact daily values and seven-day totals.
- **Snake** visits active dates on the same grid, alternating direction by column. The drawn route can cross empty cells. The animated version runs once. An ordinary image supplies the still version where motion is reduced or the picture source is unavailable.
- **Languages** measure GitHub’s attributed bytes across owned public repositories, including archived repositories and excluding forks. The grouping shows up to five recognized languages and rolls other bytes into Other. Percentages are rounded independently. This represents repository contents, including code by other authors. It says nothing about proficiency or time spent.
- **Coverage** is deliberately bounded. A GraphQL error, 100 contribution groups, unfinished pages, invalid values or a network failure stops the update. Review pagination before increasing the limits. A new installation displays an unavailable-data message. A successful observation with zero commits displays a zero-count calendar. A successful observation with no language data displays a message instead of percentages.
- **Freshness** is the UTC retrieval time of the last successful snapshot, including a valid empty response. All drawings are local files. A failed workflow leaves the last successful revision and its original timestamp in place. GitHub can cache images after a commit.

## Automation

The [workflow](.github/workflows/activity.yml) runs daily at 03:23 UTC and supports manual dispatch on the default branch. It is scoped to the public profile repository for `bhardwajraghav127-cloud`. It has no push, pull request or issue triggers. It uses a GitHub-hosted Ubuntu runner with Git and Python. It fetches the triggering revision anonymously and checks the full commit ID. There are no external actions to pin.

The first job uses repository contents read access and gives the temporary GitHub token only to the collection step. The second job validates the aggregate snapshot, builds the charts, runs tests and checks staged paths against a list of six allowed files. It needs repository contents write access. The final Git step uses that job’s temporary token to push an ordinary bot-authored snapshot commit to the triggering default branch. Branch protections and concurrent updates can reject that push. See [GitHub token scope](https://docs.github.com/en/actions/concepts/security/github_token) and [permissions syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

After publication, open **Actions → Refresh public charts → Run workflow** on the default branch. Verify the bot commit contains only the activity block in README.md and the expected activity SVGs under assets. Check the UTC date, accessible image alternatives, source links and both GitHub themes. This first run also verifies that the repository token can query the required public GraphQL fields. If access fails, review the API error category and repository permissions alongside the current GitHub documentation. Keep the unavailable state or last successful snapshot while resolving the issue.

For troubleshooting, check whether Actions and scheduled runs are enabled, then inspect test failures, API availability, query limits and branch rules. Never paste token values or raw API responses into issues or logs. To freeze the current display, disable the workflow. To undo an unwanted update, revert the individual snapshot commit through the usual review process. Old snapshots remain in public Git history even if a source repository later changes visibility.

## Adding work

Verify public visibility and authorship at review time. Read the linked work, distinguish a prototype from a deployed result, and get explicit clearance for any case study or contact link. Add a project by hand. The automation can only change aggregate charts and their README block.
