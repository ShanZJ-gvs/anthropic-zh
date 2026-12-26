import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vitepress'
import { markBilingualTypography } from './typography.mjs'

const root = fileURLToPath(new URL('../', import.meta.url))
const categories = [
  { id: 'engineering', label: 'Engineering · 工程技术' },
  { id: 'alignment', label: 'Alignment · AI 对齐与安全' },
  { id: 'science', label: 'Science · 科学研究' },
  { id: 'economics', label: 'Economics · 经济研究' },
  { id: 'frontier-red-team', label: 'Frontier Red Team · 前沿安全测试' },
  { id: 'interpretability', label: 'Interpretability · 模型可解释性' },
  { id: 'societal-impacts', label: 'Societal Impacts · 社会影响' },
]
const editions = ['zh', 'bilingual']
const editionLabels = { zh: '中文版', bilingual: '中英对照' }
const articlePath = /^(engineering|alignment|science|economics|frontier-red-team|interpretability|societal-impacts)\/([A-Za-z0-9_-]+)\/(zh|bilingual)\.md$/

// 对应原站工程文章的封面。无封面的译文直接显示标题，无需联网构建。
const covers = {
  'migrating-api-to-rust':
    'https://assets.claude.com/faac348155bf01d5c59ab38cbd05294eb2fa8197.jpg?w=1280&q=70&fm=webp&fit=max',
  'building-strong-safety-evaluations':
    'https://assets.claude.com/04a298be2efa241bd5a4a810b97c62bb8ef257dc.jpg?w=1280&q=70&fm=webp&fit=max',
  'components-of-agent-memory':
    'https://assets.claude.com/500bd9f7e6324d1a64ffed23b02919b660f4a943.jpg?w=1280&q=70&fm=webp&fit=max',
  'redesigning-source-control':
    'https://assets.claude.com/2dcf36ee05c3cd100bad233283848ccc23aa9e64.jpg?w=1280&q=70&fm=webp&fit=max',
  'how-we-contain-claude':
    'https://assets.claude.com/b6eb843219862250bc1194cb0b369ff2966d5a7b.jpg?w=1280&q=70&fm=webp&fit=max',
  'april-23-postmortem':
    'https://assets.claude.com/4e7e871bd12a301c8b287e70adaf18a08fa116b1.jpg?w=1280&q=70&fm=webp&fit=max',
  'managed-agents':
    'https://assets.claude.com/bc042c54afc1c90f628bb3a7e65df06e108fa7db.jpg?w=1280&q=70&fm=webp&fit=max',
  'claude-code-auto-mode':
    'https://assets.claude.com/9df3374050aca30df3c9807c1a2aa06a3268cedc.jpg?w=1280&q=70&fm=webp&fit=max',
  'harness-design-long-running-apps':
    'https://assets.claude.com/73495421fe8ab222bf855648fcff78749ac27cc7.jpg?w=1280&q=70&fm=webp&fit=max',
  'eval-awareness-browsecomp':
    'https://assets.claude.com/43558aee5c71627c1ce7c485e93a5f8cb1baf43f.jpg?w=1280&q=70&fm=webp&fit=max',
  'building-c-compiler':
    'https://assets.claude.com/8f13358a14aecea31d91ea5b85d80030091df0f8.jpg?w=1280&q=70&fm=webp&fit=max',
  'infrastructure-noise':
    'https://assets.claude.com/c92904f077f752dc4a5d970e683892a5bf8ce262.jpg?w=1280&q=70&fm=webp&fit=max',
  'AI-resistant-technical-evaluations':
    'https://assets.claude.com/b743f1038afc4f172f22f3b5f425bc747e09dbca.jpg?w=1280&q=70&fm=webp&fit=max',
  'effective-harnesses-for-long-running-agents':
    'https://assets.claude.com/abd0fc76a8a94e730cc46b07b85c1db1a1ff6704.jpg?w=1280&q=70&fm=webp&fit=max',
  'advanced-tool-use':
    'https://assets.claude.com/77c07ac7247022a815196450f9a4b22a90f8f558.jpg?w=1280&q=70&fm=webp&fit=max',
  'code-execution-with-mcp':
    'https://assets.claude.com/08e48f43733d11682d390dd6f87dd17815c365c6.jpg?w=1280&q=70&fm=webp&fit=max',
  'claude-code-sandboxing':
    'https://assets.claude.com/843452e83295c7d3354a2cd42054ded486b32995.jpg?w=1280&q=70&fm=webp&fit=max',
  'equipping-agents-for-the-real-world-with-agent-skills':
    'https://assets.claude.com/ca54bc6d9760e7393531d68a359d570eae936258.jpg?w=1280&q=70&fm=webp&fit=max',
  'effective-context-engineering-for-ai-agents':
    'https://assets.claude.com/f30ee982765baffdf3c90058e6e9bafe9f1e5542.jpg?w=1280&q=70&fm=webp&fit=max',
  'a-postmortem-of-three-recent-issues':
    'https://assets.claude.com/2575b9a988a9f79a6039d6b5063944cfa1c957c3.jpg?w=1280&q=70&fm=webp&fit=max',
  'writing-tools-for-agents':
    'https://assets.claude.com/0c51189956cc37d10a212ef25a85f284ba188753.jpg?w=1280&q=70&fm=webp&fit=max',
  'desktop-extensions':
    'https://assets.claude.com/0c51189956cc37d10a212ef25a85f284ba188753.jpg?w=1280&q=70&fm=webp&fit=max',
  'confidential-inference-trusted-vms':
    'https://assets.claude.com/5c85801b9edfbfc65d2aa963c5c39e1e49242e18.jpg?w=1280&q=70&fm=webp&fit=max',
  'multi-agent-research-system':
    'https://assets.claude.com/0c51189956cc37d10a212ef25a85f284ba188753.jpg?w=1280&q=70&fm=webp&fit=max',
  'claude-code-best-practices':
    'https://assets.claude.com/0c51189956cc37d10a212ef25a85f284ba188753.jpg?w=1280&q=70&fm=webp&fit=max',
  'claude-think-tool':
    'https://assets.claude.com/0c51189956cc37d10a212ef25a85f284ba188753.jpg?w=1280&q=70&fm=webp&fit=max',
  'swe-bench-sonnet':
    'https://assets.claude.com/0c51189956cc37d10a212ef25a85f284ba188753.jpg?w=1280&q=70&fm=webp&fit=max',
  'building-effective-agents':
    'https://assets.claude.com/5737fca1f63a2f45037da17ef48222174aa45b45.jpg?w=1280&q=70&fm=webp&fit=max',
  'contextual-retrieval':
    'https://assets.claude.com/abd20aaef8320bf91c2fe70f0056d4d20309e7ea.jpg?w=1280&q=70&fm=webp&fit=max',
  'demystifying-evals-for-ai-agents':
    'https://assets.claude.com/dda2a21f9030a761c6057c106f195ae377014bdb.jpg?w=1280&q=70&fm=webp&fit=max',
}

// 文章以正式译文为准，不依赖 README 表格的列顺序或链接文字。
function collectArticles() {
  const articles = []
  const seen = new Set()
  for (const category of categories) {
    const folder = join(root, category.id)
    if (!existsSync(folder)) continue
    for (const dir of readdirSync(folder, { withFileTypes: true })) {
      if (!dir.isDirectory() || !/^[A-Za-z0-9_-]+$/.test(dir.name)) continue
      const prefix = category.id + '/' + dir.name + '/'
      const files = {}
      for (const edition of editions) {
        const path = join(root, prefix + edition + '.md')
        if (existsSync(path)) {
          const text = readFileSync(path, 'utf8')
          if (text.trim()) files[edition] = text
        }
      }
      const text = files.zh || files.bilingual
      if (!text) continue
      const key = dir.name.toLowerCase()
      if (seen.has(key)) throw new Error('文章重复收录：' + dir.name)
      seen.add(key)
      const title = text.match(/^#\s+(.+)$/m)?.[1]?.trim() || dir.name
      const english = files.bilingual?.match(/^# [^\n]+\s*\n> ([^\n]+)/)?.[1]?.trim()
      const date = text.match(/^.*? · (\d{4}-\d{2}-\d{2}) · \[英文原文\]/m)?.[1]
      const source = text.match(/\[英文原文\]\((https?:\/\/[^)]+)\)/)?.[1]
      const versions = Object.keys(files).map((id) => ({
        id,
        label: editionLabels[id],
        href: '/' + prefix + id,
      }))
      articles.push({
        slug: dir.name,
        category: category.id,
        categoryLabel: category.label,
        title,
        english,
        date,
        source,
        versions,
        cover: category.id === 'engineering' && files.zh ? covers[dir.name] : undefined,
      })
    }
  }
  return articles.sort(
    (a, b) => (b.date || '').localeCompare(a.date || '') || a.slug.localeCompare(b.slug),
  )
}

const articles = collectArticles()

export default defineConfig({
  title: 'Anthropic 中文译库',
  head: [['link', { rel: 'icon', type: 'image/svg+xml', href: '/reader-icon.svg' }]],
  description: '按研究栏目分类的非官方中文全文译库。',
  lang: 'zh-CN',
  cleanUrls: true,
  appearance: { initialValue: 'light' },
  scrollOffset: 72,
  // 兼容 Cloudflare 已配置的 cp README.md index.md，也可以直接构建。
  rewrites: existsSync(join(root, 'index.md')) ? {} : { 'README.md': 'index.md' },
  srcExclude: ['**/.*/*', '**/.*/**', 'AGENTS.md', 'CLAUDE.md', 'skills/**'],
  markdown: {
    headers: { level: [2] },
    anchor: { permalink: false },
    image: { lazyLoading: true },
    config(md) {
      md.core.ruler.before('block', 'translation-header', (state) => {
        if (!articlePath.test(state.env.relativePath)) return
        // 网页中的标题、来源和版本导航由阅读页统一渲染，保留 GitHub 原文。
        const separator = state.src.indexOf('\n---\n')
        if (separator > 0 && state.src.slice(0, separator).includes('[返回译库]')) {
          state.src = state.src.slice(separator + 5)
        }
      })
      md.core.ruler.after('inline', 'bilingual-typography', markBilingualTypography)
      md.renderer.rules.table_open = () => '<div class="wide" tabindex="0"><table>'
      md.renderer.rules.table_close = () => '</table></div>'
    },
  },
  transformPageData(page) {
    if (['index.md', 'README.md'].includes(page.relativePath)) {
      return { title: 'Anthropic 中文译库', titleTemplate: false, articles, categories }
    }
    const match = articlePath.exec(page.relativePath)
    if (!match) return
    const article = articles.find((item) => item.category === match[1] && item.slug === match[2])
    if (!article) return
    const edition = match[3]
    const version = article.versions.find((item) => item.id === edition)
    if (!version) return
    return { title: article.title + ' · ' + version.label, article, edition }
  },
})
