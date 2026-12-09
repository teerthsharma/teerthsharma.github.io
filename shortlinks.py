#!/usr/bin/env python3
"""Write one short-link page per project and contribution, and sitemap.xml.

Contributions (index.html#pr-*) get a full, indexable page; projects keep a stub.

teerth.dev/nerve -> work.html#p-nerve, teerth.dev/mujoco-3396 -> index.html#pr-mujoco-3396.
GitHub Pages serves nerve.html at /nerve. Each stub carries the section's own
heading and summary as its link preview, then sends the browser on with
location.replace; crawlers don't run JS, so WhatsApp and Instagram keep the
stub's card instead of the whole page's.

    python shortlinks.py     # rewrites every stub; rerun after adding a section
"""
import html
import re

SITE = "https://teerth.dev"
SOURCES = [("work.html", "p-"), ("index.html", "pr-")]
# These paths already serve the project's own GitHub Pages site, which wins
# over a stub at the same path. Their short link is that site.
TAKEN = {"resolvent", "monodromy", "caustic", "topological-ml-toolkit"}

STUB = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Teerth Sharma</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Teerth Sharma">
<meta property="og:title" content="{title} — Teerth Sharma">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}/{slug}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}/assets/og.png">
<script>location.replace("/{target}");</script>
</head>
<body><p><a href="/{target}">{title}</a></p></body>
</html>
"""


def text(fragment):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", fragment)).strip()


def sections():
    for page, prefix in SOURCES:
        src = open(page, encoding="utf-8").read()
        for m in re.finditer(rf'<article[^>]*\bid="({prefix}[a-z0-9-]+)"', src):
            anchor = m.group(1)
            body = src[m.end():m.end() + 4000]
            # work.html cards lead with a plain-language headline and carry the
            # project name in .pt__sub and its one-liner in .pt__tagline; a
            # short link is named after the project, so prefer those two.
            sub = re.search(r'<p class="pt__sub"[^>]*>(.*?)</p>', body, re.S)
            tag = re.search(r'<p class="pt__tagline"[^>]*>(.*?)</p>', body, re.S)
            head = sub or re.search(r"<h[23][^>]*>(.*?)</h[23]>", body, re.S)
            para = (tag if sub else None) or re.search(r"<p[^>]*>(.*?)</p>", body, re.S)
            assert head and para, f"{page}#{anchor}: no heading or summary"
            desc = html.unescape(text(para.group(1)))
            if len(desc) > 200:
                desc = desc[:197].rsplit(" ", 1)[0] + "..."
            yield anchor[len(prefix):], f"{page}#{anchor}", html.unescape(text(head.group(1))), desc

# --- merge pages -------------------------------------------------------------
# Every upstream contribution gets a real, indexable page at /<slug>: the card
# from index.html (so the two never disagree) as the header, then the write-up
# from writeups.py, and TechArticle JSON-LD pointing at the Person node.
# The answer below is the JSON-LD description.
# Personal-work sections (p-*) keep the noindex stub above.
#   slug: (question, answer, project, repository, language, ISO date, landed-as)
MERGES = {
    "mujoco-3396": ("Who cut MuJoCo's island-discovery memory 1,281 times?",
        "Teerth Sharma. His MuJoCo pull request #3396 replaced the dense adjacency matrix and flood fill in island discovery with a disjoint-set forest, so scratch memory went from 5·ntree² + 36·ntree + 32 bytes to 16·ntree + 32: 1,281.6× less at ntree 4,096. It is credited by name in the MuJoCo 3.11.0 release notes.",
        "MuJoCo", "https://github.com/google-deepmind/mujoco", "C", "2026-07-20", None),
    "mujoco-warp-1541": ("Who made MuJoCo Warp island discovery faster?",
        "Teerth Sharma. mujoco_warp #1541 replaced quadratic island discovery with a linear-memory GPU disjoint-set union in three allocation-free, CUDA-graph-capturable phases: 1.513× faster by geometric mean over 2,048 worlds (99% CI 1.406× to 1.584×), with labels bitwise-identical under reordering.",
        "MuJoCo Warp", "https://github.com/google-deepmind/mujoco_warp", "Python", "2026-08-25", None),
    "mujoco-3450": ("Who made MuJoCo's convex-hull mesh loading faster?",
        "Teerth Sharma. MuJoCo #3450 replaced a second quadratic scan in convex-hull graph construction with an inverted point-id table: 15,361× fewer probes at 40,962 vertices, a cold load from 134.4 ms to 71.2 ms, and every mesh checksum byte-identical.",
        "MuJoCo", "https://github.com/google-deepmind/mujoco", "C++", "2026-08-03", None),
    "openxla-46539": ("Who made XLA's GPU reduction grouping deterministic?",
        "Teerth Sharma. openxla/xla #46539 made the union-find merge order of GPU reduction groups follow insertion order instead of hash order, so the same program stopped compiling two ways. It landed as commit 3d5df1d.",
        "OpenXLA", "https://github.com/openxla/xla", "C++", "2026-08-11", "3d5df1d"),
    "tensorflow-124410": ("Who fixed TensorFlow's collective-op ordering for reproducible distributed training?",
        "Teerth Sharma. tensorflow #124410 rebuilt the collective-ordering pass's reachability, documented as transitive but never closed, as an exact bit-matrix closure, so the emitted control edges are a function of the model alone.",
        "TensorFlow", "https://github.com/tensorflow/tensorflow", "C++", "2026-08-05", None),
    "xnnpack-10801": ("Who cut XNNPACK's inference workspace by 32 MiB?",
        "Teerth Sharma. XNNPACK #10801 made the memory planner reuse the free gap before the first live block: runtime workspace went from 144 MiB to 112 MiB and MobileNet V1 peak allocation fell 6.42%, with identical output hashes.",
        "XNNPACK", "https://github.com/google/XNNPACK", "C", "2026-07-23", None),
    "highway-3244": ("Who made Google Highway's perfect-hash builds 65 times cheaper?",
        "Teerth Sharma. google/highway #3244 pruned builder collision and scan tests by slice structure: pairwise comparisons at one million keys fell from 894,081,141 to 13,643,737, a factor of 65.5, finding exactly the same duplicates.",
        "Highway", "https://github.com/google/highway", "C++", "2026-08-05", None),
    "triton-kernels-22": ("Who wrote the sparse attention kernel in triton-lang/kernels?",
        "Teerth Sharma. triton-lang/kernels #22 added a forward-only Triton kernel that schedules causal attention blocks by a topology-derived salience score: 3.48× faster at long context, skipping 81% of blocks at 4K, within 1e-3 of the dense result. 804 lines, 17 tests.",
        "Triton kernels", "https://github.com/triton-lang/kernels", "Python", "2026-07-28", None),
    "nemo-relay-481": ("Who fixed prompt-cache reuse in NVIDIA NeMo-Relay?",
        "Teerth Sharma. NeMo-Relay #481 re-keyed the adaptive governor's learning on the stable scaffold instead of the first user message, so shared-scaffold workflows stopped fragmenting: cross-process agreement went from 0.48 to 1.00.",
        "NVIDIA NeMo-Relay", "https://github.com/NVIDIA/NeMo-Relay", "Rust", "2026-08-10", None),
    "topograph-432": ("Who made NVIDIA topograph's Kubernetes RBAC least-privilege?",
        "Teerth Sharma. topograph #432 gated every Helm RBAC rule on the selected engine and provider and drops the ClusterRole entirely when none applies; 141 of 141 chart unit tests pass.",
        "NVIDIA topograph", "https://github.com/dsx-ai-factory/topograph", "YAML", "2026-08-19", None),
    "pyrefly-4180": ("Who pinned the Pyrefly incremental recheck panic?",
        "Teerth Sharma. pyrefly #4180 added a Rust reproducer, a generated chain of 208 two-module strongly connected components, that isolates a panic past the incremental recheck budget; the mechanism was confirmed by the maintainer and shipped in Pyrefly 1.2.0 via commit 3e90baa.",
        "Pyrefly", "https://github.com/pyrefly-org/pyrefly", "Rust", "2026-07-18", "3e90baa"),
    "polychrom-79": ("Who fixed the sign of polychrom's linking number?",
        "Teerth Sharma. open2c/polychrom #79 fixed getLinkingNumber, which returned the negated Gauss linking number on every linked pair: 11 of 11 pairs now agree with a Gauss-Legendre double integral, up from 1 of 11, and valgrind's mismatched-free contexts went from 16 to 0.",
        "polychrom", "https://github.com/open2c/polychrom", "C++", "2026-10-04", None),
    "anyps5-12609": ("Who made AnyPS5's trace digest count each frame-time stall once?",
        "Teerth Sharma. AnyPS5 #12609 added persistent spikes to trace_digest: the 0-dimensional persistence of the frame-time series in one union-find pass, so each stall is listed once. Reviewers found 0 differences from a brute-force oracle on 60,000 random series.",
        "AnyPS5", "https://github.com/boykopovar/AnyPS5", "Python", "2026-11-02", None),
    "tensorflow-128930": ("Who fixed TensorFlow CombinedNonMaxSuppression dropping real detections?",
        "Teerth Sharma. tensorflow #128930 made combined non-max suppression a total order, real results before padding, then score, class and box index, so detections scoring below -1.0 no longer lose their slot: all 35,018 oracle cases match where master missed 10,302, and detection-like inputs run 22% faster.",
        "TensorFlow", "https://github.com/tensorflow/tensorflow", "C++", "2026-11-12", None),
    "zstd-4724": ("Who fixed zstd's dictionary trainer deleting the wrong segment?",
        "Teerth Sharma. meta/zstd #4724 fixed the legacy dictionary trainer's merge fixpoint, which tracked the entry to absorb by array slot after a rank sort had moved it and deleted an unrelated live segment. Over zstd's own lib/ at 48, 96 and 192 KB, wrongful deletions went from 51 to 0.",
        "Zstandard (zstd)", "https://github.com/meta/zstd", "C", "2026-12-08", None),
    "warp-2421": ("Who made NVIDIA Warp graph coloring 179 times faster?",
        "Teerth Sharma. NVIDIA/warp #2421 made the MCS graph-coloring restart scan resume from its last hit instead of index 0, removing a quadratic term on graphs of isolated particles: in Newton's coupled VBD-MPM example with 96,848 particles, builder.color() went from 2.36 s to 13.2 ms, colour groups hash-identical.",
        "NVIDIA Warp", "https://github.com/NVIDIA/warp", "C++", "2026-12-09", None),
}

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {repo_label} — Teerth Sharma</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}/{slug}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Teerth Sharma">
<meta property="og:title" content="{title} — Teerth Sharma">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}/{slug}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="article:author" content="{SITE}/">
<meta property="article:published_time" content="{date}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title} — Teerth Sharma">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/assets/og.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700;800&display=swap" rel="stylesheet">
{css}
<script type="application/ld+json">
{ld}
</script>
</head>
<body>
{nav}
<main>
<section class="band merge-page">
  <div class="wrap">
    <p class="mono muted"><a href="/#upstream">Merged fixes</a> / {repo_label}</p>
    <p class="mono muted">{status} · {lang} · <a href="{pr}">{repo_label}</a></p>
    <div class="grid grid--3">
{card}
    </div>
    <div class="wu">
      <h2>What was wrong</h2>
{wrong}
      <h2>What I changed</h2>
{change}
      <h2>Result</h2>
      <ul>
{result}
      </ul>
      <h2>How I checked it</h2>
      <ul>
{checked}
      </ul>
      <p><a href="{pr}">Read the pull request: {repo_label}</a></p>
    </div>
    <p><a class="btn--text" href="/#upstream">All {n} merged fixes</a></p>
  </div>
</section>
</main>
{foot}
{scripts}
</body>
</html>
"""


def merge_pages():
    import json
    from writeups import WRITEUPS
    src = open("index.html", encoding="utf-8").read()
    head = src[:src.index("</head>")]
    css = "\n".join(re.findall(r'<link rel="stylesheet"[^>]*>', head))
    nav = src[src.index('<nav class="nav">'):src.index("</nav>", src.index('<nav class="nav">')) + 6]
    foot = src[src.index('<footer class="foot">'):src.index("</footer>") + 9]
    scripts = "\n".join(s for s in re.findall(r"<script src=\"[^\"]+\" defer></script>", src) if "fig.js" in s or "track.js" in s)
    n = len(re.findall(r'<article class="card" id="pr-', src))
    urls = []
    for m in re.finditer(r'<article class="card" id="pr-([a-z0-9-]+)">', src):
        slug = m.group(1)
        end = src.index("</article>", m.start()) + len("</article>")
        card = src[m.start():end].replace('src="assets/', 'src="/assets/')
        card = re.sub(r'\n\s*<a class="card__link card__page"[^>]*>[^<]*</a>', '', card)
        # the card title is this page's h1
        card = re.sub(r'<h3 class="card__title">(.*?)</h3>', r'<h1 class="card__title">\1</h1>', card, count=1, flags=re.S)
        _q, answer, proj, repo, lang, date, landed = MERGES[slug]
        w = WRITEUPS[slug]
        title = text(re.search(r'card__title">(.*?)</h1>', card, re.S).group(1))
        body = text(re.search(r'card__body">(.*?)</p>', card, re.S).group(1))
        cap = text(re.search(r'card__cap mono">(.*?)</p>', card, re.S).group(1))
        pr = re.search(r'<a class="card__link" href="([^"]+)">([^<]+)</a>', card)
        pr_url, repo_label = pr.group(1), pr.group(2)
        status = (f"Landed {date} as commit {landed}" if landed else f"Merged {date}")
        desc = html.unescape(f"{body} {cap}")
        para = lambda xs: "\n".join(f"      <p>{html.escape(x, quote=False)}</p>" for x in xs)
        items = lambda xs: "\n".join(f"        <li>{html.escape(x, quote=False)}</li>" for x in xs)
        ld = [{
            "@context": "https://schema.org", "@type": "TechArticle",
            "headline": html.unescape(title), "description": answer, "url": f"{SITE}/{slug}",
            "datePublished": date, "inLanguage": "en",
            "author": {"@type": "Person", "@id": f"{SITE}/#person", "name": "Teerth Sharma", "url": SITE},
            "isBasedOn": pr_url, "citation": pr_url,
            "about": {"@type": "SoftwareSourceCode", "name": proj, "codeRepository": repo, "programmingLanguage": lang},
            "image": f"{SITE}/assets/og.png",
            "mainEntityOfPage": f"{SITE}/{slug}",
        }]
        page = PAGE.format(SITE=SITE, slug=slug, title=title, desc=html.escape(desc), date=date,
                           css=css, nav=nav, foot=foot, scripts=scripts,
                           ld=json.dumps(ld, ensure_ascii=False, indent=1).replace("</", "<\\/"),
                           repo_label=html.escape(repo_label), status=status, lang=html.escape(lang),
                           pr=pr_url, card=card, n=n,
                           wrong=para(w["wrong"]), change=para(w["change"]),
                           result=items(w["result"]), checked=items(w["checked"]))
        with open(f"{slug}.html", "w", encoding="utf-8", newline="\n") as f:
            f.write(page)
        urls.append((slug, date))
        print(f"{SITE}/{slug:<22} page, indexed")
    return urls


def write_sitemap(urls):
    import datetime
    today = datetime.date.today().isoformat()
    rows = [("", today), ("work.html", today)] + urls
    body = "\n".join(f"  <url>\n    <loc>{SITE}/{p}</loc>\n    <lastmod>{d}</lastmod>\n  </url>" for p, d in rows)
    with open("sitemap.xml", "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "\n</urlset>\n")
    print(f"sitemap.xml: {len(rows)} urls")


def main():
    written = []
    for slug, target, title, desc in sections():
        if target.startswith("index.html#pr-"):
            continue                      # merge pages are written in full below
        if slug in TAKEN:
            continue
        assert slug not in written, f"duplicate slug {slug}"
        with open(f"{slug}.html", "w", encoding="utf-8", newline="\n") as f:
            f.write(STUB.format(SITE=SITE, slug=slug, target=target,
                                title=html.escape(title), desc=html.escape(desc)))
        written.append(slug)
        print(f"{SITE}/{slug:<22} -> {target}")
    print(f"{len(written)} stubs, {len(TAKEN)} served by project sites")
    write_sitemap(merge_pages())


if __name__ == "__main__":
    main()
