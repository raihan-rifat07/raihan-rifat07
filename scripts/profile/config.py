"""Static config for the profile updater.

CURATED holds the hand-picked showcase: section -> [(repo, blurb, stack)].
The blurbs are the author's own words and stay fixed; language, stars
and live status for those repos come from the live GitHub API.

Any other public repo lands in the auto "More projects" table from its
API description. A repo that no longer exists on the account drops out
on its own — no dead links.
"""

USERNAME = "raihan-rifat07"
PROFILE_REPO = "raihan-rifat07"  # the profile repo itself — never listed

# section title -> [(repo, blurb, stack)]
CURATED = {
    "Spotlight": [
        ("MusicAPI",
         "YouTube Music-style streaming web app: search, play, lyrics and recommendations powered by JioSaavn.",
         "Python · JavaScript · Flask"),
        ("SfileUploaderAPI",
         "sfile.co fully reverse-engineered: search, browse, chunked upload and download flow with a Next.js UI.",
         "TypeScript · Next.js"),
    ],
    "Music & streaming": [
        ("MusicAPI",
         "YouTube Music-style streaming web app: search, play, lyrics and recommendations powered by JioSaavn.",
         "Python · JavaScript · Flask"),
        ("MusifyBot",
         "Telegram music bot and Mini App — discover, stream and download music with lyrics, playlists and listening history.",
         "JavaScript"),
    ],
    "Uploaders & hosting": [
        ("SfileUploaderAPI",
         "sfile.co reverse-engineered: search, browse, chunked upload and download flow with a Next.js UI.",
         "TypeScript · Next.js"),
        ("CatboxAPI",
         "Upload any file to Catbox and get a direct link. Up to 200 MB, no account, no key.",
         "TypeScript · Next.js"),
        ("UploadKonAPI",
         "Upload any file to uploadkon.ir without an account; files auto-delete after 15 days.",
         "TypeScript · Next.js"),
        ("TmpfilesAPI",
         "Upload a file, get a self-destructing download link (1 hour, up to 100 MB).",
         "TypeScript · Next.js"),
        ("FastPicAPI",
         "fastpic.org guest image hosting, fully reverse-engineered. No API key.",
         "HTML · JavaScript"),
        ("ImgurAPI",
         "Self-hosted image/video uploader with a public Imgur gallery browser (Hot/Top/Random, search, tags).",
         "JavaScript"),
        ("Mediahost",
         "Self-hosted media hosting platform with multi-provider uploads, drag-and-drop file management and a gallery.",
         "JavaScript"),
    ],
    "APIs & utilities": [
        ("PinterestAPI",
         "Unlimited Pinterest search + downloader. No API key.",
         "HTML · JavaScript"),
        ("IslamicAPI",
         "Quran, audio recitation, prayer times, Qibla, Hijri calendar, hadith, tafsir and duas. No key.",
         "HTML · JavaScript"),
        ("NewsAPI",
         "Multi-source news aggregator: 25 sources, video news + downloads, weather, breaking.",
         "HTML · JavaScript"),
        ("PasteBin",
         "Lightweight pastebin for snippets and text with shareable links.",
         "JavaScript"),
    ],
}

MORE_CAP = 15           # max rows in the auto "More projects" table
MORE_DESC_LEN = 90      # truncate API descriptions to this length
LIVE_TIMEOUT = 8        # seconds per homepage check
LIVE_WORKERS = 8        # parallel homepage checks
