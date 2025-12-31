module.exports = function(context, options) {
  return {
    name: 'docusaurus-plugin-sidebar-chatbot',
    configureWebpack(config, isServer) {
      return {
        resolve: {
          alias: {
            '@site/src/components/SidebarChatbot': require.resolve('./src/components/SidebarChatbot'),
          },
        },
      };
    },
    injectHtmlTags() {
      return {
        postBodyTags: [
          `<div id="sidebar-chatbot-container"></div>`,
        ],
      };
    },
  };
};