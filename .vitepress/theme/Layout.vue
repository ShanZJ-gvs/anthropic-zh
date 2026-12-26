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
      <a class="brand" href="/"><strong>Anthropic</strong> 中文译库</a>
      <nav aria-label="网站导航">
        <a
          class="original"
          href="https://www.anthropic.com/research"
          target="_blank"
          rel="noreferrer"
          >原站<svg aria-hidden="true"><use href="#external" /></svg
        ></a>
        <a href="https://github.com/ShanZJ-gvs/anthropic-zh" target="_blank" rel="noreferrer"
          >GitHub<svg aria-hidden="true"><use href="#external" /></svg
        ></a>
      </nav>
      <button
        id="theme"
        :aria-label="isDark ? '切换到浅色模式' : '切换到深色模式'"
        @click="isDark = !isDark"
      >
        <svg class="moon" aria-hidden="true"><use href="#moon" /></svg>
        <svg class="sun" aria-hidden="true"><use href="#sun" /></svg>
      </button>
    </header>
    <main v-if="page.articles" id="home">
      <h1 id="collection" tabindex="-1">研究文章</h1>
      <p>非官方学习项目，原文版权归相应权利人所有。如有侵权，请通过 GitHub Issues 联系维护者，我们将立即移除相关内容。</p>
      <section v-for="category in page.categories" :key="category.id" :id="category.id">
        <h2>{{ category.label }}</h2>
        <div class="articles">
        <article v-for="item in page.articles.filter(a => a.category === category.id)" :key="item.slug" class="listing">
          <a :href="item.versions[0].href">
            <img
              v-if="item.cover"
              :src="item.cover"
              alt=""
              referrerpolicy="no-referrer"
              @error="$event.target.hidden = true"
            />
            <div>
              <time v-if="item.date" :datetime="item.date">{{ item.date }}</time>
              <h2>{{ item.title }}</h2>
              <span
                >{{ item.versions[0].id === 'summary' ? '阅读摘要' : '阅读全文' }} <svg aria-hidden="true"><use href="#arrow" /></svg
              ></span>
            </div>
          </a>
        </article>
        </div>
        <p v-if="!page.articles.some(a => a.category === category.id)">暂无收录</p>
      </section>
    </main>
    <Reader v-else-if="page.article" :key="page.relativePath" />
    <main v-else-if="page.isNotFound" class="missing">
      <h1>找不到这篇文章</h1>
      <a href="/">返回译库</a>
    </main>
    <main v-else><Content /></main>
    <footer>
      <span>非官方译文及原创摘要，原文版权归相应权利人所有。</span>
      <button v-if="page.article || page.articles?.length > 3" id="top" @click="backToTop">
        返回顶部 <svg aria-hidden="true"><use href="#arrow" /></svg>
      </button>
    </footer>
  </div>
</template>
