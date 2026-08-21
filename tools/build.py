#!/usr/bin/env python3
"""Build the Markdown content library into static HTML, search data and RSS."""
from __future__ import annotations

import html
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
DATA = ROOT / "data"


def parse_value(value: str):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        return [item.strip().strip('"\'') for item in value[1:-1].split(",") if item.strip()]
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    return value.strip('"\'')


def markdown(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    fields, body = {}, text
    if text.startswith("---\n"):
        _, head, body = text.split("---\n", 2)
        for line in head.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key.strip()] = parse_value(value)
    fields["content"] = body.strip()
    fields["slug"] = fields.get("slug", path.stem)
    fields["kind"] = path.parts[-2] if path.parent != CONTENT else "writing"
    for old, new in (("summary", "description"), ("reading_time", "readingTime")):
        if new not in fields and old in fields:
            fields[new] = fields[old]
    fields.setdefault("description", "")
    fields.setdefault("date", "")
    fields.setdefault("category", "")
    fields.setdefault("tags", [])
    fields.setdefault("cover", "")
    fields.setdefault("featured", False)
    fields.setdefault("readingTime", "")
    return fields


def render_markdown(source: str) -> str:
    blocks = []
    for raw in source.split("\n\n"):
        raw = raw.strip()
        if not raw:
            continue
        if raw.startswith("## "):
            blocks.append(f"<h2>{html.escape(raw[3:])}</h2>")
        elif raw.startswith("# "):
            blocks.append(f"<h1>{html.escape(raw[2:])}</h1>")
        else:
            safe = html.escape(raw).replace("\n", "<br>")
            safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)
            blocks.append(f"<p>{safe}</p>")
    return "\n".join(blocks)


def nav(prefix: str) -> str:
    return f'''<header class="site-header"><div class="site-header__inner"><a class="wordmark" href="{prefix}index.html">昭昭予蘅</a><button class="menu-toggle" type="button" aria-label="打开导航" aria-expanded="false"><span></span><span></span></button><nav class="primary-nav"><a href="{prefix}writing/">文字</a><a href="{prefix}stories/">故事</a><a href="{prefix}ideas/">观念</a><a href="{prefix}archive/">档案</a><a href="{prefix}pages/about.html">关于</a><a href="{prefix}pages/letters.html">来信</a><a href="{prefix}search.html">搜索</a></nav></div></header>'''


def page(title: str, description: str, prefix: str, body: str, script: str = "") -> str:
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><meta name="description" content="{html.escape(description)}"><title>{html.escape(title)}｜昭昭予蘅</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Serif+Display:ital@0;1&family=Noto+Serif+SC:wght@400;500;600;700&display=swap" rel="stylesheet"><link rel="stylesheet" href="{prefix}assets/css/site.css"></head><body><div class="site-grain"></div>{nav(prefix)}<main>{body}</main><script src="{prefix}assets/js/site.js"></script>{script}</body></html>'''


def write(relative: str, source: str):
    target = ROOT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(source, encoding="utf-8")


def entry(item: dict, root_prefix: str = "") -> str:
    return f'''<article class="editorial-entry rise"><p class="editorial-entry__kind">{html.escape(item['category'])}<br>{html.escape(item['date'])}</p><a href="{root_prefix}{item['url']}"><h3>{html.escape(item['title'])}</h3><p>{html.escape(item['description'])}</p></a><i>↗</i></article>'''


def main():
    items = [markdown(path) for path in CONTENT.rglob("*.md") if path.name != "README.md"]
    for item in items:
        item["url"] = f"{item['kind']}/{item['slug']}/" if item["kind"] != "stories" else f"stories/{item['slug']}/"
    items.sort(key=lambda item: item["date"], reverse=True)
    DATA.mkdir(exist_ok=True)
    (DATA / "content.json").write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    search = [{key: item[key] for key in ("title", "description", "category", "tags", "url", "date")} for item in items]
    (DATA / "search.json").write_text(json.dumps(search, ensure_ascii=False), encoding="utf-8")

    writings = [item for item in items if item["kind"] == "writing"]
    articles = "".join(entry(item) for item in writings)
    write("writing/index.html", page("文字", "关于情绪、关系、成长与生活的文字", "../", f'''<section class="page-hero shell"><div class="page-hero__inner"><div><p class="eyebrow">Writing · a growing collection</p><h1>文字</h1></div><p class="page-hero__lead">一些关于情绪、关系、成长与人性观察的文字。</p></div></section><section class="shell writing-layout"><div class="update-section"><header><p class="eyebrow">From the archive</p><h2>最近<br><em>写下</em></h2></header><div class="editorial-list">{articles}</div></div></section>'''))
    for item in writings:
        body = f'''<div class="reading-progress"></div><header class="article-hero"><div class="article-hero__content"><p class="eyebrow">{html.escape(item['category'])}</p><h1>{html.escape(item['title'])}</h1><p class="article-subtitle">{html.escape(item['description'])}</p><div class="article-meta"><span>{item['date']}</span><span>{item['readingTime']}</span><span>{' · '.join(item['tags'])}</span></div></div></header><article class="article-body">{render_markdown(item['content'])}</article><section class="author-note"><div class="author-note__inner"><p class="eyebrow">作者后记</p><h2>写下这一篇时</h2><p>愿这些文字，在你需要的时候，成为一小段安静的陪伴。</p><a class="text-action" href="../">回到文字 <span>←</span></a></div></section>'''
        write(f"writing/{item['slug']}/index.html", page(item["title"], item["description"], "../../", body))

    archives = [item for item in items if item["kind"] == "archive"]
    cards = "".join(f'''<a class="archive-card{' archive-card--large' if item['featured'] else ''}" href="#"><p>{item['category']}</p><h2>{item['title']}</h2><time>{item['date']} →</time></a>''' for item in archives)
    write("archive/index.html", page("档案", "阅读笔记、灵感碎片、创作记录与生活观察", "../", f'''<section class="shell archive-page"><header class="archive-page__head"><div><p class="eyebrow">The working archive</p><h1>档案</h1></div><p>一些读到的、记下的、正在发生的事。</p></header><section class="archive-board">{cards}</section></section>'''))

    ideas = [item for item in items if item["kind"] == "ideas"]
    notes = "".join(f'''<a class="thought-note" href="{item['slug']}/"><h2>{item['title']}</h2><p>{item['description']}</p></a>''' for item in ideas)
    write("ideas/index.html", page("观念", "昭昭予蘅的思想笔记", "../", f'''<section class="shell ideas-page"><header class="ideas-page__intro"><p class="eyebrow">A notebook of thought</p><h1>观念</h1><p>一些正在反复思考、也愿意继续修正的问题。</p></header><section class="notebook-map">{notes}</section></section>'''))
    for item in ideas:
        write(f"ideas/{item['slug']}/index.html", page(item["title"], item["description"], "../../", f'''<header class="article-hero"><div class="article-hero__content"><p class="eyebrow">观念主题</p><h1>{item['title']}</h1><p class="article-subtitle">{item['description']}</p></div></header><article class="article-body">{render_markdown(item['content'])}</article>'''))

    stories = [item for item in items if item["kind"] == "stories"]
    story_cards = "".join(f'''<article class="book-card"><a href="{item['slug']}/"><div class="book-card__cover"><span>{item['title']}</span></div><p class="meta">{item['category']} · {item['readingTime']}</p><h3>《{item['title']}》</h3><p>{item['description']}</p></a></article>''' for item in stories)
    write("stories/index.html", page("故事", "小说、连载与创作手记", "../", f'''<section class="story-shelf"><div class="shell"><header class="story-shelf__head"><div><p class="eyebrow">Works on the shelf</p><h1>故事</h1></div></header><div class="story-grid">{story_cards}</div></div></section>'''))
    for item in stories:
        body = f'''<section class="shell novel-hero"><div class="novel-hero__cover"><p>{item['title']}</p></div><div class="novel-hero__copy"><p class="eyebrow">{item['category']}</p><h1>《{item['title']}》</h1><p class="novel-hero__intro">{item['description']}</p><p>{render_markdown(item['content'])}</p><a class="text-action" href="#chapters">开始阅读 <span>↓</span></a></div></section><section id="chapters" class="novel-section"><div class="shell novel-section__inner"><h2>章节目录</h2><div class="chapter-list"><a href="#"><span>01</span><strong>离开的人</strong><small>开始阅读 →</small></a></div></div></section>'''
        write(f"stories/{item['slug']}/index.html", page(item["title"], item["description"], "../../", body))

    rss_items = "".join(f"<item><title>{html.escape(item['title'])}</title><description>{html.escape(item['description'])}</description><link>/{item['url']}</link><pubDate>{item['date']}</pubDate></item>" for item in items)
    write("rss.xml", f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>昭昭予蘅</title><link>/</link><description>私人数字花园的更新</description>{rss_items}</channel></rss>')
    search_body = '''<section class="shell prototype-page"><p class="eyebrow">Search the garden</p><h1>搜索</h1><p class="prototype-page__lead">寻找一篇文字、一个故事，或某个正在思考的问题。</p><input class="search-input" type="search" placeholder="输入关键词" aria-label="搜索内容"><div class="prototype-page__list search-results"></div></section>'''
    search_script = '''<script>fetch('data/search.json').then(r=>r.json()).then(items=>{const input=document.querySelector('.search-input'),out=document.querySelector('.search-results');const draw=()=>{const q=input.value.trim().toLowerCase();out.innerHTML=items.filter(x=>!q||[x.title,x.description,x.category,...x.tags].join(' ').toLowerCase().includes(q)).map(x=>`<a href="${x.url}">${x.title}<span>${x.category} · ${x.date}</span></a>`).join('')};input.addEventListener('input',draw);draw()})</script>'''
    write("search.html", page("搜索", "搜索昭昭予蘅的内容", "", search_body, search_script))


if __name__ == "__main__":
    main()
