<script setup>
import { useData } from 'vitepress'
import Reader from './Reader.vue'

const { page, isDark } = useData()

function backToTop() {
  window.scrollTo({
    top: 0,
    behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth',
  })
}
</script>

<template>
  <svg
    style="position: absolute; width: 0; height: 0"
    aria-hidden="true"
    xmlns="http://www.w3.org/2000/svg"
  >
    <defs>
      <symbol id="arrow" viewBox="0 0 24 24"><path d="M3 12h17m-7-7 7 7-7 7" /></symbol>
      <symbol id="external" viewBox="0 0 24 24"><path d="M5 19 19 5M7 5h12v12" /></symbol>
      <symbol id="book" viewBox="0 0 36 28">
        <path
          d="M18 7c-4-5-10-6-15-3L1.5 23.5c5.9-2.6 11.1-2.4 16.5 1.8 5.2-4.1 10.5-4.5 16.5-1.8L33 4c-5-3-11-2-15 3Zm0 0v18"
        />
      </symbol>
      <symbol id="moon" viewBox="0 0 24 24">
        <path d="M10.4 2A10.1 10.1 0 1 0 22 16 10.25 10.25 0 0 1 10.4 2Z" />
      </symbol>
      <symbol id="sun" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="5" />
        <path
          d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2.3 2.3M17.7 17.7 20 20M4 20l2.3-2.3M17.7 6.3 20 4"
        />
      </symbol>
      <symbol id="down" viewBox="0 0 24 24"><path d="m5 9 7 7 7-7" /></symbol>
    </defs>
  </svg>
  <div class="page">
    <header class="masthead">
      <a class="brand" href="/"
        ><svg aria-hidden="true"><use href="#book" /></svg><span>Anthropic 中文译库</span></a
      >
      <nav aria-label="网站导航">
        <a
          class="github"
          href="https://github.com/ShanZJ-gvs/anthropic-zh"
          target="_blank"
          rel="noreferrer"
          >GitHub <svg aria-hidden="true"><use href="#external" /></svg
        ></a>
        <span class="separator" aria-hidden="true"></span>
        <button
          id="theme"
          :aria-label="isDark ? '切换到浅色模式' : '切换到深色模式'"
          @click="isDark = !isDark"
        >
          <svg class="moon" aria-hidden="true"><use href="#moon" /></svg
          ><svg class="sun" aria-hidden="true"><use href="#sun" /></svg>
        </button>
      </nav>
    </header>
    <main v-if="page.articles" id="home">
      <section class="intro">
        <div class="intro-copy">
          <h1 tabindex="-1">Anthropic 中文译库</h1>
          <p>
            非官方中文译库，收录 Anthropic
            的工程实践、前沿研究与<span>产品资讯</span>，提供纯中文与中英逐段对照两种版本。
          </p>
        </div>
        <img class="drawing" alt="" width="1774" height="887" src="./book.webp" />
      </section>
      <section class="library" aria-labelledby="collection">
        <div class="section-head">
          <h2 id="collection">工程实践 <i lang="en">Engineering</i></h2>
          <a
            class="source"
            href="https://www.anthropic.com/engineering"
            target="_blank"
            rel="noreferrer"
            >访问原站 <svg aria-hidden="true"><use href="#external" /></svg
          ></a>
        </div>
        <article class="listing" v-for="item in page.articles" :key="item.slug">
          <time :datetime="item.date">{{ item.date?.replaceAll('-', '.') }}</time>
          <h3>
            <a :href="item.versions[0].href">{{ item.title }}</a>
            <i v-if="item.english" lang="en">{{ item.english }}</i>
          </h3>
          <div class="choices">
            <a v-for="version in item.versions" :key="version.id" :href="version.href">
              {{ version.label }} <svg aria-hidden="true"><use href="#arrow" /></svg>
            </a>
          </div>
        </article>
        <p v-if="!page.articles.length">暂无译文</p>
      </section>
    </main>
    <Reader v-else-if="page.article" :key="page.relativePath" />
    <main v-else-if="page.isNotFound" class="missing">
      <h1>找不到这篇文章</h1>
      <a href="/">返回译库</a>
    </main>
    <main v-else><Content /></main>
    <footer>
      <span>非官方译文，原文版权归 Anthropic 所有。</span>
      <button id="top" @click="backToTop">
        返回顶部 <svg aria-hidden="true"><use href="#arrow" /></svg>
      </button>
    </footer>
  </div>
</template>
