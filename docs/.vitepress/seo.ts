import { basename } from 'node:path'
import type { HeadConfig, UserConfig } from 'vitepress'

export const hostname = 'https://docs.agentbox.id'
const retired = new Set(['a2a', 'claim', 'config', 'dashboard', 'mcp', 'register', 'verify'])
export const indexable = (path: string) => !retired.has(path) && path !== '404'

export const socialImages = {
  default: { file: 'background/assets/no-world-for-autonomous-agents.jpg', alt: 'Figures looking beyond a wall of software interfaces' },
  dinner: { file: 'background/assets/review-2026-handoff.jpg', alt: 'A paper airplane flies from a closed laptop toward a restaurant' },
  mailbox: { file: 'background/assets/soul-mailbox.jpg', alt: 'A glowing letter arrives at an open mailbox' },
  souls: { file: 'assets/souls-to-runtime.jpg', alt: 'Character cards connected to an agent runtime' },
}

const organization = {
  '@type': 'Organization', '@id': 'https://agentbox.id/#organization',
  name: 'Agentbox', url: 'https://agentbox.id/', sameAs: ['https://github.com/agentbox-id'],
}

// Use page head data so VitePress also replaces these tags on client-side navigation.
export const pageMetadata: UserConfig['transformPageData'] = page => {
  const path = page.relativePath.replace(/\.md$/, '').replace(/(^|\/)index$/, '$1')
  const head: HeadConfig[] = page.frontmatter.head ??= []
  if (!indexable(path)) {
    head.push(['meta', { name: 'robots', content: 'noindex, follow' }])
    return
  }

  const url = new URL(path, hostname).href
  const { title, description, frontmatter } = page
  const article = /^(background|research)\/.+/.test(path)
  const key = frontmatter.cover ?? 'default'
  if (!Object.hasOwn(socialImages, key)) throw new Error(`Unknown cover in ${page.filePath}: ${key}`)
  const cover = socialImages[key as keyof typeof socialImages]
  const image = hostname + '/social/' + basename(cover.file)

  const meta = (key: string, content: string) => {
    const attr = key.startsWith('twitter:') ? 'name' : 'property'
    head.push(['meta', { [attr]: key, content }])
  }

  head.push(['link', { rel: 'canonical', href: url }])
  meta('og:type', article ? 'article' : 'website')
  meta('og:site_name', organization.name)
  meta('og:url', url)
  meta('og:title', title)
  meta('og:description', description)
  meta('og:image', image)
  meta('og:image:alt', cover.alt)
  meta('twitter:card', 'summary_large_image')
  meta('twitter:title', title)
  meta('twitter:description', description)
  meta('twitter:image', image)
  meta('twitter:image:alt', cover.alt)

  const dateModified = page.lastUpdated ? new Date(page.lastUpdated).toISOString() : undefined
  const datePublished = frontmatter.published
  if (article && datePublished) meta('article:published_time', datePublished)
  if (article && dateModified) meta('article:modified_time', dateModified)

  const data = {
    '@context': 'https://schema.org',
    url, description, image, inLanguage: 'en', publisher: organization,
    ...(article ? {
      '@type': path.startsWith('background/') ? 'BlogPosting' : 'TechArticle',
      headline: title, mainEntityOfPage: url, author: organization,
      datePublished, dateModified,
    } : {
      '@type': !path ? 'WebSite' : path.endsWith('/') ? 'CollectionPage' : 'WebPage',
      name: path ? title : 'Agentbox Docs',
    }),
  }
  head.push(['script', { type: 'application/ld+json' }, JSON.stringify(data).replace(/</g, '\\u003c')])
}
