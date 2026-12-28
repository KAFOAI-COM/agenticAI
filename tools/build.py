#!/usr/bin/env python3
"""Build the Agentic AI lesson site from tools/lessons.py.

    python3 tools/build.py

Writes the lesson pages, the two home pages, the README files, sitemap.xml and
llms.txt. Python standard library only. Do not edit the generated files by hand.
"""

import html
import json
import re
from pathlib import Path

from lessons import FOLDERS, LESSONS

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://kafoai-com.github.io/agenticAI/"  # change this if the site moves
UPDATED = "2026-12-28"
# Google Search Console ownership tag for the home pages. The matching file is
# google917200b5af8c47d2.html in the root. Keep both, or Google drops the verification.
GOOGLE_VERIFICATION = "v9fUijLBt_KIkuDoVSIpeOVAk5k5DiW9aT2PvotSc_4"
CHANNEL = "https://www.youtube.com/@LearnAgenticAI-Baz"

UI = {
    "en": {
        "dir": "ltr", "locale": "en_US", "site": "Agentic AI lessons", "home": "index.html",
        "home_title": "AI agent lessons in English and Arabic: agents, MCP and tools",
        "home_h1": "Learn AI agents by giving them real work",
        "home_desc": "Free AI agent lessons by Dr. Basel Magableh: what an AI agent is, how to test one, how to build an MCP server, with prompts and code to copy.",
        "home_intro": "Short, free lessons from the Agentic AI channel. Each page has the video, the steps, and the prompts or code to copy.",
        "answer": "Short answer", "learn": "What you will learn", "steps": "Steps", "prompts": "Prompts to copy",
        "prompts_note": "Change the words in [brackets].", "code": "Code", "note": "Keep in mind", "faq": "Questions and answers",
        "chapters": "Chapters", "links": "Sources and links", "about": "About this lesson", "more": "More lessons",
        "copy": "Copy", "copied": "Copied", "other": "العربية", "watch": "Watch on YouTube", "minutes": "min",
        "video_ar": "Video in Arabic", "by": "Dr. Basel Magableh, Senior Lecturer in Computing, TU Dublin",
        "channel": "Agentic AI on YouTube", "updated": "Updated 28 December 2026",
    },
    "ar": {
        "dir": "rtl", "locale": "ar_AR", "site": "دروس Agentic AI", "home": "index-ar.html",
        "home_title": "دروس وكلاء الذكاء الاصطناعي بالعربي: الوكلاء و MCP والأدوات",
        "home_h1": "تعلّموا وكلاء الذكاء الاصطناعي بعمل حقيقي",
        "home_desc": "دروس مجانية عن وكلاء الذكاء الاصطناعي مع د. باسل مقابلة: ما هو الوكيل، وكيف تختبرونه، وكيف تبنون خادم MCP، مع أوامر وكود جاهزين للنسخ.",
        "home_intro": "دروس قصيرة ومجانية من قناة Agentic AI. في كل صفحة الفيديو والخطوات، والأوامر أو الكود الجاهز للنسخ.",
        "answer": "الجواب باختصار", "learn": "ماذا ستتعلمون", "steps": "الخطوات", "prompts": "أوامر جاهزة للنسخ",
        "prompts_note": "غيّروا الكلمات التي بين [القوسين] إن وُجدت.", "code": "الكود", "note": "تنبيه", "faq": "أسئلة وأجوبة",
        "chapters": "فصول الفيديو", "links": "المصادر والروابط", "about": "عن هذا الدرس", "more": "دروس أخرى",
        "copy": "نسخ", "copied": "تم النسخ", "other": "English", "watch": "شاهدوا على يوتيوب", "minutes": "دقيقة",
        "video_ar": "", "by": "د. باسل مقابلة، محاضر أول في الحوسبة، جامعة دبلن التقنية",
        "channel": "قناة Agentic AI على يوتيوب", "updated": "آخر تحديث: 28 ديسمبر 2026",
    },
}

CSS = """:root{--bg:#0b1220;--card:#121c31;--line:#2a3a5f;--text:#f3efe6;--soft:#b4c2dd;--gold:#e8c574}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:1.06rem/1.7 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans Arabic","Geeza Pro",Tahoma,sans-serif}
[dir=rtl] body{line-height:1.95}
main,header,footer{max-width:800px;margin:0 auto;padding:0 20px}
header{display:flex;justify-content:space-between;gap:16px;padding-top:20px;padding-bottom:20px}
a{color:var(--gold)}
a:focus-visible,button:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
h1{font-size:clamp(1.65rem,5vw,2.3rem);line-height:1.3;margin:.3em 0 .5em;text-wrap:balance}
h2{font-size:1.35rem;color:var(--gold);margin:2em 0 .6em}
h3{font-size:1.05rem;margin:1.4em 0 .4em}
.crumb,.meta,.soft{color:var(--soft);font-size:.95rem}
.answer,.note{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px}
.answer h2{margin:0 0 .3em;font-size:1.1rem}.answer p,.note p{margin:0}
.player{aspect-ratio:16/9;margin:24px 0 8px}.player.tall{aspect-ratio:9/16;max-width:320px;margin-inline:auto}
.player iframe{width:100%;height:100%;border:0;border-radius:12px;background:#000}
li{margin:.35em 0}
.block{position:relative;margin:.4em 0 1.2em}
pre{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:52px 18px 18px;overflow-x:auto;font:.95rem/1.6 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
pre.prompt{white-space:pre-wrap;font:inherit}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.93em;overflow-wrap:anywhere}
button{position:absolute;top:8px;inset-inline-end:8px;min-height:36px;padding:4px 14px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--text);font:inherit;font-size:.9rem;cursor:pointer}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:520px}
th,td{text-align:start;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}th{color:var(--gold)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:12px 0}.card h3{margin:0 0 .3em}.card p{margin:.2em 0}
footer{margin-top:56px;padding-top:20px;padding-bottom:40px;border-top:1px solid var(--line);color:var(--soft);font-size:.95rem}
"""

COPY_JS = """document.querySelectorAll('.block button').forEach(function(b){b.addEventListener('click',function(){
var t=b.parentNode.querySelector('pre').textContent,l=b.textContent;
navigator.clipboard.writeText(t).then(function(){b.textContent=b.dataset.done;setTimeout(function(){b.textContent=l},1600)})})});"""

esc = html.escape


def plain(text):
    """Strip tags and entities, for meta tags and structured data."""
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def page_path(lesson, lang):
    suffix = "" if lang == "en" else "-ar"
    return f"{lesson['folder']}/{lesson['slug']}{suffix}.html"


def home_url(lang):
    return SITE if lang == "en" else SITE + UI["ar"]["home"]


def watch_url(d):
    return f"https://www.youtube.com/watch?v={d['video']}"


def seconds(stamp):
    minutes, secs = stamp.split(":")
    return int(minutes) * 60 + int(secs)


def length(d):
    return "%d:%02d" % d["duration"]


def json_ld(graph):
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    return '<script type="application/ld+json">\n' + data.replace("</", "<\\/") + "\n</script>"


def head(lang, title, description, url, alternates, graph, image=None, home=False):
    ui = UI[lang]
    links = "\n".join(f'<link rel="alternate" hreflang="{code}" href="{href}">' for code, href in alternates)
    picture = f'\n<meta property="og:image" content="{image}">' if image else ""
    verify = f'\n<meta name="google-site-verification" content="{GOOGLE_VERIFICATION}">' if home else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{ui['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{verify}
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
{links}
<meta property="og:type" content="{'article' if image else 'website'}">
<meta property="og:site_name" content="{esc(ui['site'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{ui['locale']}">{picture}
<meta name="twitter:card" content="{'summary_large_image' if image else 'summary'}">
{json_ld(graph)}
<style>
{CSS}</style>
</head>
"""


def alternates_for(en_url, ar_url):
    return [("en", en_url), ("ar", ar_url), ("x-default", en_url)]


def author(lang):
    name = "Dr. Basel Magableh" if lang == "en" else "د. باسل مقابلة"
    return {
        "@type": "Person",
        "name": name,
        "jobTitle": "Senior Lecturer in Computing" if lang == "en" else "محاضر أول في الحوسبة",
        "affiliation": {"@type": "CollegeOrUniversity", "name": "Technological University Dublin"},
        "url": CHANNEL,
    }


def lesson_graph(lesson, lang, url):
    d, ui = lesson[lang], UI[lang]
    video = {
        "@type": "VideoObject",
        "@id": url + "#video",
        "name": d["video_title"],
        "description": d["description"],
        "thumbnailUrl": f"https://i.ytimg.com/vi/{d['video']}/hqdefault.jpg",
        "uploadDate": d["published"],
        "duration": "PT%dM%dS" % d["duration"],
        "inLanguage": d.get("video_lang", lang),
        "url": watch_url(d),
        "embedUrl": f"https://www.youtube.com/embed/{d['video']}",
    }
    if d["chapters"]:
        starts = [seconds(t) for t, _ in d["chapters"]]
        video["hasPart"] = [
            {"@type": "Clip", "name": name, "startOffset": start, "endOffset": end, "url": f"{watch_url(d)}&t={start}s"}
            for (_, name), start, end in zip(d["chapters"], starts, starts[1:] + [d["duration"][0] * 60 + d["duration"][1]])
        ]
    return [
        {
            "@type": ["LearningResource", "Article"],
            "@id": url + "#lesson",
            "headline": d["title"],
            "name": d["title"],
            "description": d["description"],
            "url": url,
            "inLanguage": lang,
            "isAccessibleForFree": True,
            "learningResourceType": "Lesson",
            "teaches": [plain(x) for x in d["learn"]],
            "datePublished": UPDATED,
            "dateModified": UPDATED,
            "image": video["thumbnailUrl"],
            "author": author(lang),
            "publisher": {"@type": "Organization", "name": "Agentic AI", "url": CHANNEL},
            "video": {"@id": url + "#video"},
        },
        video,
        {
            "@type": "FAQPage",
            "@id": url + "#faq",
            "inLanguage": lang,
            "mainEntity": [
                {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
                for q, a in d["faq"]
            ],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": ui["site"], "item": home_url(lang)},
                {"@type": "ListItem", "position": 2, "name": d["title"], "item": url},
            ],
        },
    ]


def footer(lang):
    ui = UI[lang]
    return f"""<footer>
<p>{esc(ui['by'])}. <a href="{CHANNEL}">{esc(ui['channel'])}</a>.</p>
<p>{esc(ui['updated'])}</p>
</footer>"""


def copy_block(text, css, ui, direction=None):
    d = f' dir="{direction}"' if direction else ""
    return (f'<div class="block"{d}><button type="button" data-done="{ui["copied"]}">{ui["copy"]}</button>'
            f'<pre class="{css}">{esc(text)}</pre></div>')


def lesson_page(lesson, lang):
    d, ui = lesson[lang], UI[lang]
    other = "ar" if lang == "en" else "en"
    folder = next(f for f in FOLDERS if f["id"] == lesson["folder"])
    url = SITE + page_path(lesson, lang)
    alternates = alternates_for(SITE + page_path(lesson, "en"), SITE + page_path(lesson, "ar"))
    out = [head(lang, d["title"], d["description"], url, alternates, lesson_graph(lesson, lang, url),
                f"https://i.ytimg.com/vi/{d['video']}/hqdefault.jpg")]
    add = out.append
    tall = " tall" if lesson["slug"] == "chatgpt-skydive" else ""
    add(f"""<body>
<header><a href="../{ui['home']}">{esc(ui['site'])}</a><a href="../{page_path(lesson, other)}" hreflang="{other}" lang="{other}">{ui['other']}</a></header>
<main>
<p class="crumb"><a href="../{ui['home']}#{folder['id']}">{esc(folder[lang][0])}</a></p>
<h1>{esc(d['title'])}</h1>
<div class="answer"><h2>{ui['answer']}</h2><p>{d['answer']}</p></div>
<div class="player{tall}"><iframe src="https://www.youtube-nocookie.com/embed/{d['video']}" title="{esc(d['video_title'])}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>
<p class="meta"><a href="{watch_url(d)}">{ui['watch']}</a> · {length(d)}{' · ' + ui['video_ar'] if d.get('video_lang') else ''}</p>
<h2>{ui['learn']}</h2>
<ul>""")
    out += [f"<li>{x}</li>" for x in d["learn"]]
    add(f"</ul>\n<h2>{ui['steps']}</h2>\n<ol>")
    out += [f"<li><strong>{esc(name)}.</strong> {text}</li>" for name, text in d["steps"]]
    add("</ol>")
    if d.get("prompts"):
        add(f"<h2>{ui['prompts']}</h2>")
        if any("[" in text for _, text in d["prompts"]):
            add(f"<p class=\"soft\">{ui['prompts_note']}</p>")
        for name, text in d["prompts"]:
            add(f"<h3>{esc(name)}</h3>\n{copy_block(text, 'prompt', ui)}")
    if d.get("code"):
        add(f"<h2>{ui['code']}</h2>")
        for name, text in d["code"]:
            add(f"<h3>{esc(name)}</h3>\n{copy_block(text, 'code', ui, 'ltr')}")
    if d.get("results"):
        r = d["results"]
        add(f"<h2>{esc(r['heading'])}</h2>\n<div class=\"scroll\"><table><thead><tr>"
            + "".join(f'<th scope="col">{esc(c)}</th>' for c in r["head"]) + "</tr></thead><tbody>")
        out += ["<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in r["rows"]]
        add(f"</tbody></table></div>\n<p>{esc(r['note'])}</p>")
    if d.get("note"):
        add(f"<h2>{ui['note']}</h2>\n<div class=\"note\"><p>{d['note']}</p></div>")
    add(f"<h2>{ui['faq']}</h2>")
    out += [f"<h3>{esc(q)}</h3>\n<p>{a}</p>" for q, a in d["faq"]]
    if d["chapters"]:
        add(f"<h2>{ui['chapters']}</h2>\n<ul>")
        out += [f'<li><a href="{watch_url(d)}&amp;t={seconds(t)}s">{t}</a> {esc(name)}</li>' for t, name in d["chapters"]]
        add("</ul>")
    if d.get("links"):
        add(f"<h2>{ui['links']}</h2>\n<ul>")
        out += [f'<li><a href="{href}">{esc(name)}</a></li>' for name, href in d["links"]]
        add("</ul>")
    add(f"<h2>{ui['about']}</h2>\n<p>{esc(d['about'])}</p>\n<h2>{ui['more']}</h2>\n<ul>")
    out += [f'<li><a href="../{page_path(x, lang)}">{esc(x[lang]["title"])}</a></li>' for x in LESSONS if x is not lesson]
    add(f"</ul>\n</main>\n{footer(lang)}\n<script>{COPY_JS}</script>\n</body>\n</html>\n")
    return "\n".join(out)


def home_page(lang):
    ui = UI[lang]
    other = "ar" if lang == "en" else "en"
    url = home_url(lang)
    graph = [
        {"@type": "WebSite", "@id": SITE + "#site", "name": ui["site"], "url": url, "inLanguage": lang, "description": ui["home_desc"]},
        {
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": x[lang]["title"], "url": SITE + page_path(x, lang)}
                for i, x in enumerate(LESSONS, 1)
            ],
        },
    ]
    out = [head(lang, ui["home_title"], ui["home_desc"], url, alternates_for(home_url("en"), home_url("ar")), graph, home=True)]
    out.append(f"""<body>
<header><span>{esc(ui['site'])}</span><a href="{UI[other]['home']}" hreflang="{other}" lang="{other}">{ui['other']}</a></header>
<main>
<h1>{esc(ui['home_h1'])}</h1>
<p>{esc(ui['home_intro'])}</p>""")
    for folder in FOLDERS:
        name, about = folder[lang]
        out.append(f'<section id="{folder["id"]}">\n<h2>{esc(name)}</h2>\n<p class="soft">{esc(about)}</p>')
        for x in (x for x in LESSONS if x["folder"] == folder["id"]):
            d = x[lang]
            extra = " · " + ui["video_ar"] if d.get("video_lang") else ""
            out.append(f'<div class="card"><h3><a href="{page_path(x, lang)}">{esc(d["title"])}</a></h3>'
                       f'<p>{esc(d["description"])}</p><p class="meta">{length(d)}{extra}</p></div>')
        out.append("</section>")
    out.append(f"</main>\n{footer(lang)}\n</body>\n</html>\n")
    return "\n".join(out)


def table(lessons, prefix=""):
    rows = ["| Lesson | الدرس | Video |", "|---|---|---|"]
    for x in lessons:
        en, ar = x["en"], x["ar"]
        videos = f"[العربية]({watch_url(ar)})" if en.get("video_lang") else f"[English]({watch_url(en)}) · [العربية]({watch_url(ar)})"
        rows.append(f"| [{en['title']}]({prefix}{page_path(x, 'en')}) | [{ar['title']}]({prefix}{page_path(x, 'ar')}) | {videos} |")
    return "\n".join(rows)


def root_readme():
    parts = [f"""# Agentic AI lessons · دروس وكلاء الذكاء الاصطناعي

{UI['en']['home_desc']}

{UI['ar']['home_desc']}

Channel · القناة: [Agentic AI on YouTube]({CHANNEL})
"""]
    for f in FOLDERS:
        parts.append(f"## [{f['en'][0]} · {f['ar'][0]}]({f['id']}/)\n\n{f['en'][1]}\n\n{f['ar'][1]}\n\n"
                     + table([x for x in LESSONS if x["folder"] == f["id"]]) + "\n")
    parts.append("""## Add a lesson

1. Wait until the video is public on the channel.
2. Add it to `tools/lessons.py`, in English and Arabic.
3. Run `python3 tools/build.py`. It rebuilds the pages, the README files, `sitemap.xml` and `llms.txt`.

Do not edit the generated pages by hand. No video or audio files are kept here.

Hala is an AI character. Each lesson page says which pictures and voices are made with AI.
""")
    return "\n".join(parts)


def folder_readme(f):
    lessons = [x for x in LESSONS if x["folder"] == f["id"]]
    return (f"# {f['en'][0]} · {f['ar'][0]}\n\n{f['en'][1]}\n\n{f['ar'][1]}\n\n" + table(lessons, "../")
            + "\n\n[All lessons · كل الدروس](../README.md)\n")


def sitemap():
    pairs = [(home_url("en"), home_url("ar"))] + [(SITE + page_path(x, "en"), SITE + page_path(x, "ar")) for x in LESSONS]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for en, ar in pairs:
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{c}" href="{u}"/>' for c, u in alternates_for(en, ar))
        out += [f"<url><loc>{u}</loc><lastmod>{UPDATED}</lastmod>{links}</url>" for u in (en, ar)]
    return "\n".join(out + ["</urlset>", ""])


def llms():
    out = ["# Agentic AI lessons", "", "> " + UI["en"]["home_desc"], "",
           "Every lesson has an English page and an Arabic page. Hala, who appears in the videos, is an AI character."]
    for lang, label in (("en", "English"), ("ar", "العربية")):
        out += ["", f"## {label}", ""]
        out += [f"- [{x[lang]['title']}]({SITE}{page_path(x, lang)}): {plain(x[lang]['answer'])}" for x in LESSONS]
    return "\n".join(out) + "\n"


def main():
    files = {"index.html": home_page("en"), "index-ar.html": home_page("ar"), "README.md": root_readme(),
             "sitemap.xml": sitemap(), "llms.txt": llms(), ".nojekyll": ""}
    for f in FOLDERS:
        files[f"{f['id']}/README.md"] = folder_readme(f)
    for x in LESSONS:
        for lang in ("en", "ar"):
            files[page_path(x, lang)] = lesson_page(x, lang)
    for name, text in files.items():
        path = ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"Wrote {len(files)} files.")


if __name__ == "__main__":
    main()
