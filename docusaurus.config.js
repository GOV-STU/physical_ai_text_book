// @ts-check
// `@type` JSDoc annotations allow IDEs and type checkers to type-check this file
// even if it's using CommonJS.

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Physical AI & Humanoid Robotics – AI Systems in the Physical World',
  tagline: 'AI-Native Technical Textbook Platform',
  favicon: 'img/favicon.ico',

  url: 'https://your-username.github.io',
  baseUrl: '/book2/',

  organizationName: 'your-username',
  projectName: 'book2',

  markdown: {
    hooks: {
      onBrokenMarkdownLinks: 'warn',
      onBrokenMarkdownImages: 'ignore',
    },
  },

  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: require.resolve('./sidebars.js'),
          editUrl: 'https://github.com/your-username/book2/tree/main/',
          routeBasePath: '/', // ✅ Serve docs at root
        },
        blog: false,
        theme: {
          customCss: require.resolve('./src/css/custom.css'),
        },
      },
    ],
  ],

  themeConfig: {
    image: 'img/docusaurus-social-card.jpg',

    navbar: {
      title: '', // No text
      logo: undefined, // No logo
      items: [
        {
          type: 'docSidebar',
          sidebarId: 'tutorialSidebar',
          position: 'left',
          label: 'Textbook',
        },
        {
          href: 'https://github.com/your-username/book2',
          label: 'GitHub',
          position: 'right',
        },
      ],
    },

    footer: undefined, // No footer

    prism: {
      theme: require('prism-react-renderer').themes.github,
      darkTheme: require('prism-react-renderer').themes.dracula,
    },
  },
};

module.exports = config;
