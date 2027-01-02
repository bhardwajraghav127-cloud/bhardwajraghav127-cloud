<h1><picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="assets/hero.svg?v=2">
  <img width="100%" src="assets/hero-still.svg?v=2" alt="Raghav Sharma — Computer Science Undergraduate. Full-Stack Development, DSA and AI Reliability.">
</picture></h1>

<p>
  <a href="https://www.linkedin.com/in/raghav-bhardwaj-7b9356378"><img src="assets/contact-linkedin.svg" width="136" height="44" alt="Open my LinkedIn profile"></a>
  <a href="https://leetcode.com/u/Raghav127/"><img src="assets/contact-leetcode.svg" width="136" height="44" alt="Open my LeetCode profile"></a>
  <a href="mailto:authenticrb018@gmail.com"><img src="assets/contact-email.svg" width="136" height="44" alt="Contact me by email"></a>
</p>

<!-- profile-stats:start -->

<p align="left">
<picture><source media="(max-width: 540px) and (prefers-color-scheme: light)" width="92" height="20" srcset="https://komarev.com/ghpvc/?username=bhardwajraghav127-cloud&amp;label=Approx.+views&amp;style=flat-square&amp;color=087488"><source media="(max-width: 540px)" width="92" height="20" srcset="https://komarev.com/ghpvc/?username=bhardwajraghav127-cloud&amp;label=Approx.+views&amp;style=flat-square&amp;color=246c82"><source media="(prefers-color-scheme: light)" srcset="https://komarev.com/ghpvc/?username=bhardwajraghav127-cloud&amp;label=Approx.+views&amp;style=flat-square&amp;color=087488"><img width="138" height="30" align="middle" src="https://komarev.com/ghpvc/?username=bhardwajraghav127-cloud&amp;label=Approx.+views&amp;style=flat-square&amp;color=246c82" alt="Approximate GitHub profile page views, counted by Komarev"></picture>&nbsp;<picture><source media="(max-width: 540px) and (prefers-color-scheme: light)" width="92" height="20" srcset="assets/stat-followers-light.svg"><source media="(max-width: 540px)" width="92" height="20" srcset="assets/stat-followers.svg"><source media="(prefers-color-scheme: light)" srcset="assets/stat-followers-light.svg"><img width="138" height="30" align="middle" src="assets/stat-followers.svg" alt="Followers"></picture>&nbsp;<picture><source media="(max-width: 540px) and (prefers-color-scheme: light)" width="92" height="20" srcset="assets/stat-repositories-light.svg"><source media="(max-width: 540px)" width="92" height="20" srcset="assets/stat-repositories.svg"><source media="(prefers-color-scheme: light)" srcset="assets/stat-repositories-light.svg"><img width="138" height="30" align="middle" src="assets/stat-repositories.svg" alt="Public repositories"></picture>
</p>

<p align="left">
<picture><source media="(max-width: 540px) and (prefers-color-scheme: light)" width="92" height="20" srcset="assets/stat-contributions-light.svg"><source media="(max-width: 540px)" width="92" height="20" srcset="assets/stat-contributions.svg"><source media="(prefers-color-scheme: light)" srcset="assets/stat-contributions-light.svg"><img width="138" height="30" align="middle" src="assets/stat-contributions.svg" alt="Annual contributions"></picture>&nbsp;<picture><source media="(max-width: 540px) and (prefers-color-scheme: light)" width="92" height="20" srcset="assets/stat-streak-light.svg"><source media="(max-width: 540px)" width="92" height="20" srcset="assets/stat-streak.svg"><source media="(prefers-color-scheme: light)" srcset="assets/stat-streak-light.svg"><img width="138" height="30" align="middle" src="assets/stat-streak.svg" alt="Current streak"></picture>&nbsp;<picture><source media="(max-width: 540px) and (prefers-color-scheme: light)" width="92" height="20" srcset="assets/stat-stars-light.svg"><source media="(max-width: 540px)" width="92" height="20" srcset="assets/stat-stars.svg"><source media="(prefers-color-scheme: light)" srcset="assets/stat-stars-light.svg"><img width="138" height="30" align="middle" src="assets/stat-stars.svg" alt="Total stars earned"></picture>
</p>

<!-- profile-stats:end -->

[Projects](#featured-projects) · [Engineering lab](#engineering-lab) · [Skills](#technical-skills) · [GitHub activity](#github-activity)

I’m **Raghav Sharma**, a computer science student developing my skills in software engineering and full-stack development. I’m interested in how systems make decisions, from finding paths through graphs to making AI-assisted reviews easier to evaluate.

## Featured projects

### code-helper

![Concept illustration showing a local codebase flowing through a Python CLI into a Gemini-assisted review.](assets/code-helper.svg)

A security-first **Python CLI** for local codebase analysis and **Gemini-powered code reviews**. Its public repository uses Typer and includes pytest and GitHub Actions.

[View code-helper on GitHub](https://github.com/bhardwajraghav127-cloud/code-helper)

### PathForge AI

![Concept illustration of a road network with route alternatives and highlighted junctions.](assets/pathforge-ai.svg)

A **TypeScript** repository describing a **C++ and WebAssembly** project for road routing, traffic simulation and fleet optimization.

[Visit the PathForge AI project](https://path-forge-ai-frontend.vercel.app)

[View PathForge AI on GitHub](https://github.com/bhardwajraghav127-cloud/-PathForge-AI)

## Engineering lab

### Trace Router

[![The shortest path on a grid avoids blocked cells and connects both pads in 24 moves.](assets/router.svg)](scripts/router.py)

A Python breadth-first search recovers the shortest route on an unweighted grid. The illustrated route takes **24 moves**.

<details>
<summary>How the router proves the distance</summary>

Breadth-first search visits cells in order of distance. Recording the previous cell on first visit lets the solver recover a shortest path from the destination.

The [tests](scripts/test_profile.py) compare the solver with an independent distance calculation across all 128 obstacle layouts on a 3 × 3 board with fixed opposite corners. To try a different layout, edit `BOARD` in the [solver](scripts/router.py) and run `python3 scripts/router.py`.

</details>

### Activity Renderer

[![Public GitHub observations pass through validation before they become SVG charts.](assets/renderer.svg)](scripts/render.py)

A Python pipeline validates public GitHub data and turns a single snapshot into several accessible SVG views.

<details>
<summary>What happens when GitHub returns a partial response?</summary>

An incomplete response can make an active week look quiet. The [collector](scripts/collect.py) checks for errors and unfinished pages, filters restricted entries and passes only aggregates to the [renderer](scripts/render.py). The [workflow](.github/workflows/activity.yml) publishes an update only after validation. A failed refresh leaves the last successful snapshot and its timestamp in place.

</details>

## Technical skills

**Demonstrated in the featured work and lab**

- **Programming languages** · Python and C++
- **Developer tools** · Git, GitHub Actions and command-line tooling
- **Testing** · Python `unittest`, exhaustive small-case checks and simulated API failures
- **Engineering concepts** · Breadth-first search, graph modeling, data validation and WebAssembly

**Currently studying**

- **Frontend** · Component-based interfaces, responsive design and accessibility
- **Backend** · API design, service boundaries and full-stack integration
- **Databases** · SQL, relational modeling and query design

<details>
<summary>Learning and research interests</summary>

I’m studying data structures and algorithms, software engineering and system design. For analytical practice, I use the router to reason about when changing the cost model calls for a different search algorithm. I’m also interested in AI reliability, particularly how to evaluate model behavior and communicate uncertainty.

</details>

## GitHub activity

<!-- activity:start -->

Annual contributions: **107** · Eligible commits: **18** · Current streak · days: **0** · Longest streak · days: **10** · Active days: **16** · Peak in one day: **22**. Average per active day: **6.69**.

**2026-01-02 through 2027-01-01 UTC** · 365 complete days. The total matches the public profile calendar for this window.

![Annual contribution overview. Exact figures are listed above.](assets/overview.svg)

![Contribution heatmap by date, with five intensity levels.](assets/calendar.svg)

![Monthly totals and cumulative growth. Exact values are in the table below.](assets/monthly.svg)

![Contribution types from GitHub. Exact counts and availability are listed below.](assets/breakdown.svg)

<details>
<summary>Explore the annual 3D terrain and contribution snake</summary>

![Isometric terrain for the same annual calendar.](assets/terrain.svg)

<picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="assets/snake.svg">
  <img width="100%" src="assets/snake-still.svg" alt="A path through active dates in the annual contribution calendar.">
</picture>

</details>

![Share of GitHub-attributed bytes across owned public non-fork repositories. TypeScript 55.0%, C++ 27.4%, Python 12.8%, CSS 1.9%, JavaScript 1.3%, Other 1.6%.](assets/languages.svg)

<details>
<summary>Read the underlying counts</summary>

Eligible commits: 18 · Pull requests: 0 · Issues: 0 · Pull request reviews: 0 · Repositories created: 3. Restricted aggregate: 85. It is never added to the calendar total.

Partial months at the edges count only dates in the window. The current streak ends on the last complete UTC date.

| Month (UTC) | Contributions | Cumulative |
| --- | ---: | ---: |
| Jan 2026 | 0 | 0 |
| Feb 2026 | 0 | 0 |
| Mar 2026 | 0 | 0 |
| Apr 2026 | 0 | 0 |
| May 2026 | 0 | 0 |
| Jun 2026 | 0 | 0 |
| Jul 2026 | 0 | 0 |
| Aug 2026 | 0 | 0 |
| Sep 2026 | 1 | 1 |
| Oct 2026 | 0 | 1 |
| Nov 2026 | 3 | 4 |
| Dec 2026 | 103 | 107 |
| Jan 2027 | 0 | 107 |

| First date (UTC) | Daily counts in date order |
| --- | --- |
| 2026-01-02 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-01-09 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-01-16 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-01-23 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-01-30 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-02-06 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-02-13 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-02-20 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-02-27 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-03-06 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-03-13 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-03-20 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-03-27 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-04-03 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-04-10 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-04-17 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-04-24 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-05-01 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-05-08 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-05-15 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-05-22 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-05-29 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-06-05 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-06-12 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-06-19 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-06-26 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-07-03 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-07-10 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-07-17 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-07-24 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-07-31 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-08-07 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-08-14 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-08-21 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-08-28 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-09-04 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-09-11 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-09-18 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-09-25 | 1, 0, 0, 0, 0, 0, 0 |
| 2026-10-02 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-10-09 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-10-16 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-10-23 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-10-30 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-11-06 | 0, 0, 0, 0, 0, 0, 3 |
| 2026-11-13 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-11-20 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-11-27 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-12-04 | 0, 0, 0, 0, 0, 0, 0 |
| 2026-12-11 | 0, 5, 4, 0, 3, 1, 4 |
| 2026-12-18 | 3, 9, 11, 15, 17, 5, 22 |
| 2026-12-25 | 0, 2, 0, 0, 2, 0, 0 |
| 2027-01-01 | 0 |

</details>

Last successful refresh on 02 Jan 2027 at 10:30:51 UTC. [Chart methodology](MAINTENANCE.md#data-scope)

<!-- activity:end -->

<img width="100%" src="assets/footer.svg" alt="">

**Raghav Sharma** · [Raghav Sharma on GitHub](https://github.com/bhardwajraghav127-cloud) · [Back to projects](#featured-projects)
