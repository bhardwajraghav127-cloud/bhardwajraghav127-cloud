# Maintaining Raghav Sharma’s profile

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

The [collector](scripts/collect.py) requests a GitHub GraphQL contribution calendar, numeric category totals, follower and public-repository totals, and public non-fork repository star and language aggregates. A separate anonymous read of the official GitHub profile calendar must match all 365 daily counts before the publisher accepts the data. No private names, URLs, repository contents, or author metadata are requested. The README embeds one live badge for approximate profile views from [Komarev’s open source profile views counter](https://github.com/antonkomarev/github-profile-views-counter); it counts page hits rather than unique visitors and may be stale or unavailable. [GitHub GraphQL schema](https://docs.github.com/en/graphql/reference/users) · [Profile contributions reference](https://docs.github.com/en/account-and-profile/reference/profile-contributions-reference)

- **Window.** The calendar covers exactly 365 complete UTC dates, through yesterday. GitHub's profile header can include today and its visible window or signed-in scope can differ. The 84-day public-commit chart is a historical snapshot with a narrower scope.
- **Calendar and streaks.** The API calendar total must equal its daily sum. The five intensity levels come directly from GitHub. The current streak runs through the last included date, and the longest streak is limited to the window. The peak and active-day average use the same daily counts. The average is unavailable when there are no active days.
- **Types.** Eligible commits, pull requests, issues, reviews, and repository creation totals come from GitHub's aggregate fields. Those totals can cover less than the full calendar. Overlapping or unreconcilable category counts are withheld. Restricted counts are shown only when the API reports a positive anonymous aggregate. The calendar total stands on its own and never has restricted counts added to it.
- **Visuals.** The heatmap uses Sunday-start weeks and leaves dates outside the window blank. The terrain uses the same cells and logarithmic heights. The monthly chart uses independent monthly and cumulative scales, with exact values in the text table. The snake runs once and has a static reduced-motion fallback.
- **Languages.** Byte totals cover owned public non-fork repositories, including archives. The chart groups less common languages under Other. Language bytes describe the repositories, including code written by others.
- **Profile panel.** Exactly six values appear in the compact panel below the social links. Public repository count follows GitHub’s owner/public repository connection. Stars sum `stargazerCount` across those owned public repositories while excluding forks. Each generated metric uses its own light and dark SVGs. The scheduled job does not request the Komarev badge.
- **Validation.** Missing dates, GraphQL errors, incomplete language pages, unreadable public calendar markup and any public/authenticated mismatch fail closed. The existing snapshot and timestamp remain intact.

## Automation

The [workflow](.github/workflows/activity.yml) runs daily at 03:23 UTC and supports manual dispatch on the default branch. It is scoped to the public profile repository for `bhardwajraghav127-cloud`. It has no push, pull request or issue triggers. It uses a GitHub-hosted Ubuntu runner with Git and Python. It fetches the triggering revision anonymously and checks the full commit ID. There are no external actions to pin.

The first job uses repository contents read access and gives the temporary GitHub token only to the collection step. The second job validates the aggregate snapshot, builds the charts, runs tests and checks staged paths against an explicit allowlist. It needs repository contents write access. The final Git step uses that job’s temporary token to push an ordinary bot-authored snapshot commit to the triggering default branch. Branch protections and concurrent updates can reject that push. See [GitHub token scope](https://docs.github.com/en/actions/concepts/security/github_token) and [permissions syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

After publication, open **Actions → Refresh annual activity → Run workflow** on the default branch. Verify the bot commit contains only the activity block in README.md and the expected activity SVGs under assets. Check the UTC date, accessible image alternatives, source links and both GitHub themes. This first run also verifies that the repository-scoped Actions token can query the required public GraphQL fields and read the public calendar. Re-running the same snapshot does not write a timestamp-only commit. If access fails, review the API error category and repository permissions alongside the current GitHub documentation. Keep the unavailable state or last successful snapshot while resolving the issue.

For troubleshooting, check whether Actions and scheduled runs are enabled, then inspect test failures, API availability, query limits and branch rules. Never paste token values or raw API responses into issues or logs. To freeze the current display, disable the workflow. To undo an unwanted update, revert the individual snapshot commit through the usual review process. Old snapshots remain in public Git history even if a source repository later changes visibility.

## Adding work

Verify public visibility and authorship at review time. Read the linked work, distinguish a prototype from a deployed result, and get explicit clearance for any case study or contact link. Add a project by hand. The automation can only change aggregate charts and their README block.
