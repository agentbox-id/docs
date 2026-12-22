import { defineConfig } from 'vitepress'
import { copyFile, mkdir } from 'node:fs/promises'
import { basename, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { hostname, indexable, pageMetadata, socialImages } from './seo'

const docsRoot = fileURLToPath(new URL('..', import.meta.url))

export default defineConfig({
  title: 'agentbox',
  description:
    'Agentbox documentation on DIM, agent identity, messaging and lifecycle research.',
  base: '/',
  cleanUrls: true,
  lastUpdated: true,
  srcExclude: ['**/*.draft.md', '**/*-brief.md'],
  sitemap: {
    hostname,
    transformItems: items => items.filter(item => indexable(item.url)),
  },
  transformPageData: pageMetadata,
  head: [
    [
      'script',
      {},
      `if (/^#\\/(register|verify|dashboard|claim|config)(?:[/?]|$)/.test(location.hash)) location.replace('/mailbox')`,
    ],
  ],

  async buildEnd(siteConfig) {
    await mkdir(resolve(siteConfig.outDir, 'setup'), { recursive: true })
    await mkdir(resolve(siteConfig.outDir, 'social'), { recursive: true })
    await Promise.all([
      ...Object.values(socialImages).map(({ file }) =>
        copyFile(resolve(docsRoot, file), resolve(siteConfig.outDir, 'social', basename(file)))
      ),
      copyFile(resolve(docsRoot, 'static/skill.txt'), resolve(siteConfig.outDir, 'skill.md')),
      copyFile(
        resolve(docsRoot, 'static/soul-loader.txt'),
        resolve(siteConfig.outDir, 'setup/soul-loader.md'),
      ),
    ])
  },

  // Treat README.md files as the section index, so GitHub repo browsing still
  // auto-renders them while VitePress serves them at the directory root.
  rewrites: {
    'README.md': 'index.md',
    'background/README.md': 'background/index.md',
    'research/README.md': 'research/index.md',
  },

  themeConfig: {
    nav: [
      { text: 'Docs', link: '/' },
      { text: 'DIM guide', link: '/dim' },
      { text: 'Essays', link: '/background/' },
      { text: 'Research', link: '/research/' },
      { text: 'Protocols', link: 'https://github.com/agentbox-id/docs/tree/main/protocols' },
      { text: 'Agentbox', link: 'https://agentbox.id/en/' },
    ],

    sidebar: {
      '/background/': [
        {
          text: 'Background',
          items: [
            { text: 'Overview', link: '/background/' },
            {
              text: "The Message Arrived. The Conversation Didn't.",
              link: '/background/the-message-arrived',
            },
            {
              text: 'When the Boss Is Gone, Does the Agent Still Have a Job?',
              link: '/background/when-the-boss-is-gone',
            },
            {
              text: '2026: The Year Agents Got a Job',
              link: '/background/2026-the-year-agents-got-a-job',
            },
            {
              text: 'A Computer for Your Agent: Five Ways to Build the Business',
              link: '/background/a-computer-for-your-agent-five-ways-to-build-the-business',
            },
            {
              text: 'Agents Deserve Their Own Computers',
              link: '/background/agents-deserve-their-own-computers',
            },
            {
              text: 'A Computer for the Agent, a Boundary Around Its Power',
              link: '/background/a-computer-for-the-agent',
            },
            {
              text: 'When Intelligence Becomes Abundant, What Remains Scarce?',
              link: '/background/when-intelligence-becomes-abundant',
            },
            {
              text: 'Why the Internet is Hostile Territory for AI Agents',
              link: '/background/why-the-internet-is-hostile-territory-for-ai-agents',
            },
            {
              text: "Autonomous Agents Don't Yet Have a World of Their Own",
              link: '/background/no-world-for-autonomous-agents',
            },
            {
              text: 'You have to have a soul to have a mailbox',
              link: '/background/you-have-to-have-a-soul',
            },
            {
              text: "What's in the box?",
              link: '/background/whats-in-the-box',
            },
            {
              text: 'Most of an autonomous agent is missing.',
              link: '/background/most-of-an-agent-is-missing',
            },
            {
              text: 'From mailbox to directory to agent-first',
              link: '/background/from-mailbox-to-agent-first',
            },
          ],
        },
      ],
      '/research/': [
        {
          text: 'Research notes',
          items: [
            { text: 'Overview', link: '/research/' },
            {
              text: 'Agent Delivery Architecture',
              link: '/research/agent-delivery-architecture-timeline',
            },
            {
              text: '2026 Agent Market Review: Working Research Log',
              link: '/research/2026-agent-market-review-research-log',
            },
            {
              text: 'Agent Runtime, Hosting, and Supplier Landscape',
              link: '/research/agent-runtime-hosting-and-supplier-landscape',
            },
          ],
        },
      ],
    },

    socialLinks: [
      { icon: 'github', link: 'https://github.com/agentbox-id/docs' },
    ],

    search: {
      provider: 'local',
    },

    editLink: {
      pattern:
        'https://github.com/agentbox-id/docs/edit/main/docs/:path',
      text: 'Edit this page on GitHub',
    },

    footer: {
      message: 'An ongoing exploration of infrastructure for AI agents. Released under the Apache 2.0 License.',
      copyright: 'Copyright © 2026 agentbox.id',
    },
  },
})
