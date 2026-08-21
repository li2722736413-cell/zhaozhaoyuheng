#!/usr/bin/env ruby
# Static content builder. Run: ruby tools/build.rb
require 'yaml'
require 'json'
require 'fileutils'
require 'cgi'
require 'date'

ROOT = File.expand_path('..', __dir__)
CONTENT = File.join(ROOT, 'content')

def esc(text) CGI.escapeHTML(text.to_s) end
def write(path, value)
  FileUtils.mkdir_p(File.dirname(path))
  File.write(path, value)
end
def markdown(source)
  source.split(/\n\n+/).map do |part|
    part = part.strip
    next '' if part.empty?
    part.start_with?('## ') ? "<h2>#{esc(part[3..])}</h2>" : "<p>#{esc(part).gsub("\n", '<br>')}</p>"
  end.join("\n")
end
def nav(prefix)
  %(<header class="site-header"><div class="site-header__inner"><a class="wordmark" href="#{prefix}index.html">昭昭予蘅</a><button class="menu-toggle" type="button" aria-label="打开导航" aria-expanded="false"><span></span><span></span></button><nav class="primary-nav"><a href="#{prefix}writing/">文字</a><a href="#{prefix}stories/">故事</a><a href="#{prefix}ideas/">观念</a><a href="#{prefix}archive/">档案</a><a href="#{prefix}pages/about.html">关于</a><a href="#{prefix}pages/letters.html">来信</a><a href="#{prefix}search.html">搜索</a></nav></div></header>)
end
def layout(title, description, prefix, body, extra = '')
  %(<!doctype html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><meta name="description" content="#{esc(description)}"><title>#{esc(title)}｜昭昭予蘅</title><link rel="stylesheet" href="#{prefix}assets/css/site.css"></head><body><div class="site-grain"></div>#{nav(prefix)}<main>#{body}</main><script src="#{prefix}assets/js/site.js"></script>#{extra}</body></html>)
end

items = Dir.glob(File.join(CONTENT, '**', '*.md')).reject { |file| File.basename(file) == 'README.md' }.map do |file|
  raw = File.read(file, encoding: 'UTF-8')
  front, body = raw.split(/^---\s*$/m, 3)[1..2]
  data = YAML.safe_load(front, permitted_classes: [Date], aliases: false) || {}
  relative_parts = file.sub(CONTENT + '/', '').split('/')
  kind = relative_parts.length > 2 && relative_parts[0] == 'stories' ? 'chapter' : File.basename(File.dirname(file))
  data['story'] = relative_parts[1] if kind == 'chapter'
  data['slug'] ||= File.basename(file, '.md')
  data['kind'] = kind
  data['description'] ||= data['summary'] || ''
  data['readingTime'] ||= data['reading_time'] || ''
  data['tags'] ||= []
  data['featured'] = !!data['featured']
  data['content'] = body.to_s.strip
  data['url'] = kind == 'chapter' ? "stories/#{data['story']}/#{data['slug']}/" : "#{kind}/#{data['slug']}/"
  data
end.sort_by { |x| x['date'].to_s }.reverse

FileUtils.mkdir_p(File.join(ROOT, 'data'))
write(File.join(ROOT, 'data/content.json'), JSON.pretty_generate(items))
write(File.join(ROOT, 'data/search.json'), JSON.generate(items.map { |x| x.slice('title', 'description', 'date', 'category', 'tags', 'url') }))

writings = items.select { |x| x['kind'] == 'writing' }
entries = writings.map { |x| %(<article class="editorial-entry"><p class="editorial-entry__kind">#{esc(x['category'])}<br>#{esc(x['date'])}</p><a href="#{x['slug']}/"><h3>#{esc(x['title'])}</h3><p>#{esc(x['description'])}</p></a><i>↗</i></article>) }.join
writing_body = %(<section class="page-hero shell"><div class="page-hero__inner"><div><p class="eyebrow">Writing · a growing collection</p><h1>文字</h1></div><p class="page-hero__lead">一些关于情绪、关系、成长与人性观察的文字。</p></div></section><section class="shell writing-layout"><div class="update-section"><header><p class="eyebrow">From the archive</p><h2>最近<br><em>写下</em></h2></header><div class="editorial-list">#{entries}</div></div></section>)
write(File.join(ROOT, 'writing/index.html'), layout('文字', '关于情绪、关系、成长与生活的文字', '../', writing_body))
writings.each do |x|
  body = %(<div class="reading-progress"></div><header class="article-hero"><div class="article-hero__content"><p class="eyebrow">#{esc(x['category'])}</p><h1>#{esc(x['title'])}</h1><p class="article-subtitle">#{esc(x['description'])}</p><div class="article-meta"><span>#{esc(x['date'])}</span><span>#{esc(x['readingTime'])}</span><span>#{esc(x['tags'].join(' · '))}</span></div></div></header><article class="article-body">#{markdown(x['content'])}</article><section class="author-note"><div class="author-note__inner"><p class="eyebrow">作者后记</p><h2>写下这一篇时</h2><p>愿这些文字，在你需要的时候，成为一小段安静的陪伴。</p><a class="text-action" href="../">回到文字 <span>←</span></a></div></section>)
  write(File.join(ROOT, 'writing', x['slug'], 'index.html'), layout(x['title'], x['description'], '../../', body))
end

archives = items.select { |x| x['kind'] == 'archive' }
cards = archives.map { |x| %(<a class="archive-card#{' archive-card--large' if x['featured']}" href="#"><p>#{esc(x['category'])}</p><h2>#{esc(x['title'])}</h2><time>#{esc(x['date'])} →</time></a>) }.join
write(File.join(ROOT, 'archive/index.html'), layout('档案', '阅读笔记、灵感碎片、创作记录与生活观察', '../', %(<section class="shell archive-page"><header class="archive-page__head"><div><p class="eyebrow">The working archive</p><h1>档案</h1></div><p>一些读到的、记下的、正在发生的事。</p></header><section class="archive-board">#{cards}</section></section>)))

ideas = items.select { |x| x['kind'] == 'ideas' }
notes = ideas.map { |x| %(<a class="thought-note" href="#{x['slug']}/"><h2>#{esc(x['title'])}</h2><p>#{esc(x['description'])}</p></a>) }.join
write(File.join(ROOT, 'ideas/index.html'), layout('观念', '昭昭予蘅的思想笔记', '../', %(<section class="shell ideas-page"><header class="ideas-page__intro"><p class="eyebrow">A notebook of thought</p><h1>观念</h1><p>一些正在反复思考、也愿意继续修正的问题。</p></header><section class="notebook-map">#{notes}</section></section>)))
ideas.each { |x| write(File.join(ROOT, 'ideas', x['slug'], 'index.html'), layout(x['title'], x['description'], '../../', %(<header class="article-hero"><div class="article-hero__content"><p class="eyebrow">观念主题</p><h1>#{esc(x['title'])}</h1><p class="article-subtitle">#{esc(x['description'])}</p></div></header><article class="article-body">#{markdown(x['content'])}</article>))) }

stories = items.select { |x| x['kind'] == 'stories' }
books = stories.map { |x| %(<article class="book-card"><a href="#{x['slug']}/"><div class="book-card__cover"><span>#{esc(x['title'])}</span></div><p class="meta">#{esc(x['category'])} · #{esc(x['readingTime'])}</p><h3>《#{esc(x['title'])}》</h3><p>#{esc(x['description'])}</p></a></article>) }.join
write(File.join(ROOT, 'stories/index.html'), layout('故事', '小说、连载与创作手记', '../', %(<section class="story-shelf"><div class="shell"><header class="story-shelf__head"><div><p class="eyebrow">Works on the shelf</p><h1>故事</h1></div></header><div class="story-grid">#{books}</div></div></section>)))
stories.each do |x|
  chapters = items.select { |item| item['kind'] == 'chapter' && item['story'] == x['slug'] }
  chapter_links = chapters.map.with_index { |chapter, index| %(<a href="#{chapter['slug']}/"><span>#{format('%02d', index + 1)}</span><strong>#{esc(chapter['title'])}</strong><small>阅读 →</small></a>) }.join
  chapter_links = '<p>章节正在整理中。</p>' if chapter_links.empty?
  story_body = %(<section class="shell novel-hero"><div class="novel-hero__cover"><p>#{esc(x['title'])}</p></div><div class="novel-hero__copy"><p class="eyebrow">#{esc(x['category'])}</p><h1>《#{esc(x['title'])}》</h1><p class="novel-hero__intro">#{esc(x['description'])}</p>#{markdown(x['content'])}<a class="text-action" href="#chapters">开始阅读 <span>↓</span></a></div></section><section id="chapters" class="novel-section"><div class="shell novel-section__inner"><h2>章节目录</h2><div class="chapter-list">#{chapter_links}</div></div></section>)
  write(File.join(ROOT, 'stories', x['slug'], 'index.html'), layout(x['title'], x['description'], '../../', story_body))
end
items.select { |x| x['kind'] == 'chapter' }.each do |x|
  write(File.join(ROOT, 'stories', x['story'], x['slug'], 'index.html'), layout(x['title'], x['description'], '../../../', %(<header class="article-hero"><div class="article-hero__content"><p class="eyebrow">《#{esc(x['story'])}》 · 章节</p><h1>#{esc(x['title'])}</h1><p class="article-subtitle">#{esc(x['description'])}</p></div></header><article class="article-body">#{markdown(x['content'])}</article>)))
end

rss = items.map { |x| %(<item><title>#{esc(x['title'])}</title><description>#{esc(x['description'])}</description><link>/#{x['url']}</link><pubDate>#{esc(x['date'])}</pubDate></item>) }.join
write(File.join(ROOT, 'rss.xml'), %(<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>昭昭予蘅</title><link>/</link><description>私人数字花园的更新</description>#{rss}</channel></rss>))
search = %(<section class="shell prototype-page"><p class="eyebrow">Search the garden</p><h1>搜索</h1><p class="prototype-page__lead">寻找一篇文字、一个故事，或某个正在思考的问题。</p><input class="search-input" type="search" placeholder="输入关键词" aria-label="搜索内容"><div class="prototype-page__list search-results"></div></section>)
script = %(<script>fetch('data/search.json').then(r=>r.json()).then(items=>{const i=document.querySelector('.search-input'),o=document.querySelector('.search-results'),d=()=>{let q=i.value.toLowerCase();o.innerHTML=items.filter(x=>!q||[x.title,x.description,x.category,...x.tags].join(' ').toLowerCase().includes(q)).map(x=>`<a href="${x.url}">${x.title}<span>${x.category} · ${x.date}</span></a>`).join('')};i.oninput=d;d()})</script>)
write(File.join(ROOT, 'search.html'), layout('搜索', '搜索昭昭予蘅的内容', '', search, script))
