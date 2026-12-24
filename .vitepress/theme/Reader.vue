<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useData } from 'vitepress'

const { page, site } = useData()
const active = ref('')
const menu = ref()
const selected = computed(() => active.value || page.value.headers[0]?.slug)
let sections = []

function updateSection() {
  const atEnd =
    window.scrollY > 0 && window.scrollY + innerHeight >= document.documentElement.scrollHeight - 2
  const current = atEnd
    ? sections.at(-1)
    : sections.findLast((el) => el.getBoundingClientRect().top <= site.value.scrollOffset + 12)
  active.value = current?.id || ''
}

function closeMenu(event) {
  if (menu.value?.open && !menu.value.contains(event.target)) menu.value.open = false
}

onMounted(() => {
  sections = [...document.querySelectorAll('#prose h2[id]')]
  updateSection()
  window.addEventListener('scroll', updateSection, { passive: true })
  window.addEventListener('resize', updateSection)
  document.addEventListener('click', closeMenu)
})
onUnmounted(() => {
  window.removeEventListener('scroll', updateSection)
  window.removeEventListener('resize', updateSection)
  document.removeEventListener('click', closeMenu)
})
</script>

<template>
  <main id="reading">
    <a class="back" href="/"
      ><svg aria-hidden="true"><use href="#arrow" /></svg>返回译库</a
    >
    <h1>{{ page.article.title }}</h1>
    <i v-if="page.article.english" class="subtitle" lang="en">{{ page.article.english }}</i>
    <div class="byline">
      <div class="credit">
        Anthropic Engineering
        <template v-if="page.article.date">
          <span>·</span
          ><time :datetime="page.article.date">{{ page.article.date.replaceAll('-', '.') }}</time>
        </template>
        <template v-if="page.article.source">
          <span>·</span>
          <a :href="page.article.source" target="_blank" rel="noreferrer"
            >英文原文 <svg aria-hidden="true"><use href="#external" /></svg
          ></a>
        </template>
      </div>
      <nav class="versions" aria-label="阅读版本">
        <a
          v-for="version in page.article.versions"
          :key="version.id"
          :href="version.href + (active ? '#' + active : '')"
          :aria-current="page.edition === version.id ? 'page' : undefined"
          >{{ version.label }}</a
        >
        <details
          v-if="page.headers.length"
          class="compact"
          ref="menu"
          @keydown.esc="menu.open = false"
        >
          <summary>
            文章目录 <svg aria-hidden="true"><use href="#down" /></svg>
          </summary>
          <div class="links">
            <a
              v-for="h in page.headers"
              :key="h.slug"
              :href="h.link"
              @click="menu.open = false"
              :aria-current="selected === h.slug ? 'location' : undefined"
              >{{ h.title }}</a
            >
          </div>
        </details>
      </nav>
    </div>
    <div class="columns">
      <article id="prose"><Content /></article>
      <aside v-if="page.headers.length" aria-label="章节导航">
        <h2>文章目录</h2>
        <nav class="links">
          <a
            v-for="h in page.headers"
            :key="h.slug"
            :href="h.link"
            :aria-current="selected === h.slug ? 'location' : undefined"
            >{{ h.title }}</a
          >
        </nav>
      </aside>
    </div>
  </main>
</template>
