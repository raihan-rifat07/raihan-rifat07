# Profile automation

This repo is a GitHub profile README that updates itself. Everything
below runs on GitHub Actions — no local setup needed.

## Structure

```
.
├── README.md                      # the profile (auto-updated blocks inside)
├── assets/
│   ├── hero-dark.svg              # static hero banner (dark)
│   ├── hero-light.svg             # static hero banner (light)
│   ├── telemetry.svg              # generated daily by update-profile
│   ├── achievements-dark.svg      # generated daily by update-profile
│   ├── achievements-light.svg     # generated daily by update-profile
│   └── metrics/                   # generated daily by metrics
├── profile-3d-contrib/            # generated daily by profile-3d
├── docs/
│   └── automation.md              # this file
├── scripts/
│   ├── update_profile.py          # entrypoint: `python3 scripts/update_profile.py`
│   ├── test_achievements.py       # tests: `python3 -m unittest discover -s scripts -p "test_*.py"`
│   └── profile/                   # the updater package (stdlib only)
│       ├── config.py              # curated project sections + constants
│       ├── github.py              # GitHub REST client + homepage live-check
│       ├── telemetry.py           # live telemetry card (numbers + SVG)
│       ├── activity.py            # recent activity block
│       ├── projects.py            # 'All projects' section builder
│       ├── achievements.py        # achievements: tab parse + local SVG (dark/light)
│       ├── badges.py              # total-stars badge
│       └── render.py              # README marker-block replacement
└── .github/workflows/
    ├── snake.yml                  # contribution snake (00:30 UTC)
    ├── profile-3d.yml             # 3D contribution graph (01:00 UTC)
    ├── update-profile.yml         # telemetry + activity + projects (02:00 UTC)
    └── metrics.yml                # lowlighter/metrics SVGs (03:00 UTC)
```

## Workflows

| Workflow | Schedule (UTC) | What it does | Commits |
| :-- | :-- | :-- | :-- |
| `snake` | 00:30 daily | Contribution snake via Platane/snk | `output` branch |
| `profile-3d` | 01:00 daily | 3D contribution graph via yoshi389111/github-profile-3d-contrib | `profile-3d-contrib/` |
| `update-profile` | 02:00 daily | Telemetry SVG, recent activity, project tables, total-stars badge, achievements SVGs | `README.md`, `assets/telemetry.svg`, `assets/achievements-*.svg` |
| `metrics` | 03:00 daily | Contributors, starred topics, starred repos, reactions, achievements, PageSpeed via lowlighter/metrics | `assets/metrics/` |

Every workflow also has `workflow_dispatch` (run it by hand from the
Actions tab) and a `push` trigger on its own file, so editing a workflow
runs it right away. Schedules are staggered by an hour so two jobs never
push to `main` at the same time.

## How the README updates

`scripts/update_profile.py` fetches the public GitHub API and rewrites
four marker blocks in `README.md` — everything between
`<!-- X:START -->` and `<!-- X:END -->` is generated, everything outside
is hand-written and never touched:

| Block | Content |
| :-- | :-- |
| `TELEMETRY` | `<img>` embed of `assets/telemetry.svg` (year progress, account age, repo/star/follower counts, top languages) |
| `ACTIVITY` | 5 most recently updated public repos |
| `PROJECTS` | Whole 'All projects' section — live repo count, Spotlight, curated category tables, auto 'More projects' table |
| `TOTAL-STARS` | Shields badge with total stars across public repos |
| `ACHIEVEMENTS` | `<picture>` embed of `assets/achievements-dark.svg` / `assets/achievements-light.svg` |

## Achievements

Done the playground way (the old `raihan-rifat007` profile repo): a
build script fetches real data, renders local SVG assets (dark + light)
and Actions commits them — no third-party service.

- Source: the public achievements tab (`github.com/<user>?tab=achievements`,
  no token needed — the page is public). Parsed in
  `scripts/profile/achievements.py`: name + tier from the badge image
  filename (`<slug>-default-...png` is the base tier,
  `bronze`/`silver`/`gold` are higher tiers).
- A higher tier on GitHub changes the filename, so the daily run picks
  the level-up automatically. Levels only rise through real activity:
  Pull Shark's next tier needs 16 merged pull requests; Starstruck
  needs 16 stars on one repository.
- Fail-soft: if the tab cannot be fetched or parsed, the old SVGs and
  the old README block stay untouched.
- Why not lowlighter/metrics? Its achievements plugin is broken
  upstream — its query asks for the deprecated classic Projects API and
  renders an "Unexpected error" box. No token fixes that. The metrics
  workflow step is left running in case upstream fixes it.
- Tests: `python3 -m unittest discover -s scripts -p "test_*.py"`.

## Project tables

Curated sections live in `scripts/profile/config.py` (`CURATED`): the
blurb and stack for each showcase repo are the author's own words and
stay fixed. Language, stars and live status come from the API on every
run. Any other public repo goes into the auto **More projects** table
(stars desc, then updated desc, max 15 rows) from its API description.

Homepages are live-checked (HEAD, GET fallback, 8s timeout, 8 parallel
workers) — a **Live** link only shows when the demo actually answers.
A repo that disappears from the account drops out on its own, so no
dead links.

To feature a repo, add it to `CURATED` in `config.py` (section, blurb,
stack) and push — the next run picks it up.

## Run it locally

```bash
GITHUB_TOKEN=... python3 scripts/update_profile.py
```

Without a token it still works — unauthenticated GitHub API calls are
limited to 60/hr, and one run uses 2 calls plus the homepage checks.
