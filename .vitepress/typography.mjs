// Annotate existing source-language passages for typography and screen readers.
// This changes presentation only; Markdown and translated text remain untouched.
function isEnglish(tokens) {
  const text = tokens.flatMap(token => token.children || [token])
    .filter(token => token.type === 'text' || token.type === 'code_inline')
    .map(token => token.content)
    .join(' ')
  const latin = (text.match(/[a-zA-Z]/g) || []).length
  const han = (text.match(/\p{Script=Han}/gu) || []).length
  return latin >= 2 && latin > han * 4
}

export function markBilingualTypography(state) {
  if (!state.env.relativePath?.endsWith('/bilingual.md')) return
  const tokens = state.tokens
  let listDepth = 0
  for (let i = 0; i < tokens.length; i++) {
    const token = tokens[i]
    if (token.type === 'list_item_open') listDepth++
    if (token.type === 'list_item_close') listDepth--
    if (token.type === 'blockquote_open') {
      const end = tokens.findIndex((later, j) => j > i
        && later.type === 'blockquote_close' && later.level === token.level)
      if (end > i && isEnglish(tokens.slice(i + 1, end))) {
        token.attrJoin('class', 'translation-en')
        token.attrSet('lang', 'en')
      }
    }
    // The project renders bilingual list entries as Chinese<br>English.
    // Mark only an unambiguous top-level break inside a list item, not
    // tables, code, or the content's own nested inline formatting.
    if (token.type === 'inline' && listDepth > 0 && token.children) {
      const children = token.children
      const split = children.findIndex(child => child.type === 'html_inline'
        && child.level === 0 && /^<br\s*\/?\s*>$/i.test(child.content))
      if (split < 1 || !isEnglish(children.slice(split + 1))) continue
      const start = new state.Token('html_inline', '', 0)
      start.content = '<span class="translation-en" lang="en">'
      const end = new state.Token('html_inline', '', 0)
      end.content = '</span>'
      children.splice(split + 1, 0, start)
      children.push(end)
    }
  }
}
