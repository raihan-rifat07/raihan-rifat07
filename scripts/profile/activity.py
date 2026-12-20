"""Recent activity block: the 5 most recently updated public repos."""


def build_activity(repos):
    lines = []
    for r in repos[:5]:
        updated = r["updated_at"][:10]
        lang = r.get("language") or "—"
        desc = (r.get("description") or "").strip()
        if len(desc) > 90:
            desc = desc[:87] + "…"
        lines.append(
            f"- [{r['name']}]({r['html_url']}) · `{updated}` · {lang}"
            + (f" — {desc}" if desc else "")
        )
    return "\n".join(lines)
