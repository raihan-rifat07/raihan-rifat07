"""Build the auto-generated 'All projects' README section.

Curated sections come from config.CURATED (hand-written blurbs, kept as
the author wrote them); language, stars and live status come from the
live GitHub API. Any other public repo lands in the auto 'More projects'
table from its API description. A repo that no longer exists on the
account drops out on its own — no dead links.
"""

from .config import CURATED, MORE_CAP, MORE_DESC_LEN, PROFILE_REPO


def _links(repo, live):
    links = f"[Repo]({repo['html_url']})"
    home = (repo.get("homepage") or "").strip()
    if home and live:
        links += f" · [Live]({home})"
    return links


def _cell(text):
    return (text or "").replace("|", ",").replace("\n", " ").strip()


def _spotlight_cell(name, blurb, stack, repo, live):
    cell = (
        f'<b><a href="{repo["html_url"]}">{name}</a></b> — {_cell(blurb)}<br>\n'
        f"      <sub>{stack}</sub>"
    )
    home = (repo.get("homepage") or "").strip()
    if home and live:
        cell += f' · <a href="{home}">Live</a>'
    cell += f' · <a href="{repo["html_url"]}">Repo</a>'
    return cell


def build_projects(repos):
    by_name = {r["name"]: r for r in repos}
    curated_names = set()
    for items in CURATED.values():
        for name, _blurb, _stack in items:
            curated_names.add(name)

    total = len([r for r in repos if r["name"] != PROFILE_REPO])
    lines = []
    lines.append(
        f"{total} public repos — every one runs on real data, no mocks. "
        "Live demos are marked below; the rest are self-hosted from their repos."
    )
    lines.append("")
    lines.append("### Spotlight")
    lines.append("")
    lines.append("<table>")
    lines.append("  <tr>")
    for name, blurb, stack in CURATED["Spotlight"]:
        repo = by_name.get(name)
        if repo is None:
            continue
        lines.append('    <td width="50%">')
        lines.append(
            "      " + _spotlight_cell(name, blurb, stack, repo, repo.get("_live", False))
        )
        lines.append("    </td>")
    lines.append("  </tr>")
    lines.append("</table>")
    lines.append("")

    for section, items in CURATED.items():
        if section == "Spotlight":
            continue
        title = section.replace("&", "&amp;")
        lines.append("<details open>")
        lines.append(f"<summary><h3>{title}</h3></summary>")
        lines.append("")
        lines.append("| Project | What it does | Stack | Links |")
        lines.append("| :-- | :-- | :-- | :-- |")
        for name, blurb, stack in items:
            repo = by_name.get(name)
            if repo is None:
                continue
            lines.append(
                f"| **[{name}]({repo['html_url']})** | {_cell(blurb)} | {stack} | "
                f"{_links(repo, repo.get('_live', False))} |"
            )
        lines.append("")
        lines.append("</details>")
        lines.append("")

    others = [
        r for r in repos
        if r["name"] not in curated_names and r["name"] != PROFILE_REPO
    ]
    others.sort(key=lambda r: r["updated_at"], reverse=True)
    others.sort(key=lambda r: r["stargazers_count"], reverse=True)
    if others:
        lines.append("<details open>")
        lines.append("<summary><h3>More projects</h3></summary>")
        lines.append("")
        lines.append("| Project | What it does | Stack | Links |")
        lines.append("| :-- | :-- | :-- | :-- |")
        for r in others[:MORE_CAP]:
            desc = (r.get("description") or "").strip()
            if len(desc) > MORE_DESC_LEN:
                desc = desc[:MORE_DESC_LEN - 1] + "…"
            lang = r.get("language") or "—"
            lines.append(
                f"| **[{r['name']}]({r['html_url']})** | {_cell(desc)} | {lang} | "
                f"{_links(r, r.get('_live', False))} |"
            )
        lines.append("")
        lines.append("</details>")

    return "\n".join(lines).rstrip() + "\n"
