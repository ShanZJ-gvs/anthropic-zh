import assert from 'node:assert/strict'
import { createMarkdownRenderer } from 'vitepress'
import { markBilingualTypography } from '../typography.mjs'

const md = await createMarkdownRenderer(process.cwd(), { config(md) { md.core.ruler.after('inline', 'bilingual-typography', markBilingualTypography) } })
const fixture = [
  '中文正文。',
  '',
  '> This is the English counterpart.',
  '',
  '> 这是一段真实的中文引用，包含 Claude Agent。',
  '',
  '> This is the translation counterpart, including [a link](https://example.com).',
  '',
  '- **中文列表。**<br>**An English list item.**',
  '',
  '\x60\x60\x60text',
  'Example <br> should remain code',
  '\x60\x60\x60',
].join('\n')
const bi = md.render(fixture, { relativePath: 'engineering/demo/bilingual.md' })
assert.equal((bi.match(/<blockquote class="translation-en" lang="en">/g)||[]).length,2)
assert.match(bi,/<blockquote>\s*<p>这是一段真实的中文引用/)
assert.match(bi,/<br><span class="translation-en" lang="en"><strong>An English list item\.<\/strong><\/span>/)
assert.match(bi,/Example (?:&lt;|&#x3C;)br(?:&gt;|>) should remain code/)
assert.match(bi,/<a href="https:\/\/example\.com"[^>]*>a link<\/a>/)
assert.doesNotMatch(md.render(fixture, { relativePath: 'engineering/demo/zh.md' }),/translation-en/)
assert.doesNotMatch(md.render(fixture, { relativePath: 'README.md' }),/translation-en/)
console.log('双语段、中文引文、内联列表、链接、代码与纯中文路由通过')
