<h1><picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="assets/hero.svg">
  <img width="100%" src="assets/hero-still.svg" alt="Raghav Sharma — Midnight Engineering">
</picture></h1>

<p>
  <a href="https://www.linkedin.com/in/raghav-bhardwaj-7b9356378"><img src="assets/contact-linkedin.svg" width="136" height="44" alt="Open my LinkedIn profile"></a>
  <a href="https://leetcode.com/u/Raghav127/"><img src="assets/contact-leetcode.svg" width="136" height="44" alt="Open my LeetCode profile"></a>
  <a href="mailto:authenticrb018@gmail.com"><img src="assets/contact-email.svg" width="136" height="44" alt="Contact me by email"></a>
</p>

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

**6 public commit contributions** on 2 active days. Peak of 4 in one day. Window 2026-10-01 to 2026-12-23 UTC.

![Calendar of public commit contributions by UTC date. Exact daily values follow below when there is activity.](assets/calendar.svg)

<details>
<summary>Explore the 3D contribution terrain</summary>

![Isometric view of the same calendar, with taller bars for busier dates.](assets/terrain.svg)

</details>

<details>
<summary>Follow the contribution snake</summary>

<picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="assets/snake.svg">
  <img width="100%" src="assets/snake-still.svg" alt="A snake visits days with public commits in the same twelve-week window.">
</picture>

</details>

![Language share by bytes in owned public repositories excluding forks. TypeScript 59.8%, C++ 29.9%, Python 5.1%, CSS 2.0%, JavaScript 1.5%, Other 1.7%.](assets/languages.svg)

<details>
<summary>Read the chart values as text</summary>

**6 public commit contributions** over 2 active days. Each row lists seven consecutive UTC days, starting on the date shown.

| Week starting | Daily counts | Total |
| --- | --- | ---: |
| 2026-10-01 | 0, 0, 0, 0, 0, 0, 0 | 0 |
| 2026-10-08 | 0, 0, 0, 0, 0, 0, 0 | 0 |
| 2026-10-15 | 0, 0, 0, 0, 0, 0, 0 | 0 |
| 2026-10-22 | 0, 0, 0, 0, 0, 0, 0 | 0 |
| 2026-10-29 | 0, 0, 0, 0, 0, 0, 0 | 0 |
| 2026-11-05 | 0, 0, 0, 0, 0, 0, 0 | 0 |
| 2026-11-12 | 2, 0, 0, 0, 0, 0, 0 | 2 |
| 2026-11-19 | 0, 0, 0, 0, 0, 0, 0 | 0 |
| 2026-11-26 | 0, 0, 0, 0, 0, 0, 0 | 0 |
| 2026-12-03 | 0, 0, 0, 0, 0, 0, 0 | 0 |
| 2026-12-10 | 0, 0, 4, 0, 0, 0, 0 | 4 |
| 2026-12-17 | 0, 0, 0, 0, 0, 0, 0 | 0 |

**Share of code bytes** in owned public repositories, excluding forks.

- TypeScript — 59.8%
- C++ — 29.9%
- Python — 5.1%
- CSS — 2.0%
- JavaScript — 1.5%
- Other — 1.7%

</details>

Last successful refresh on 24 Dec 2026 at 10:49:05 UTC. [Chart methodology](MAINTENANCE.md#data-scope)

<!-- activity:end -->

<img width="100%" src="assets/footer.svg" alt="">

**Midnight Engineering** · [Raghav Sharma on GitHub](https://github.com/bhardwajraghav127-cloud) · [Back to projects](#featured-projects)
