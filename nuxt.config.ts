import pkg from "./package.json";

// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: "2025-05-15",
  devtools: { enabled: true },
  devServer: {
    port: 3030,
  },
  modules: ["@nuxtjs/i18n", "@pinia/nuxt", "pinia-plugin-persistedstate/nuxt"],
  css: [
    "bootstrap/dist/css/bootstrap.min.css",
    "@fortawesome/fontawesome-svg-core/styles.css",
    "@vue-flow/core/dist/style.css",
    "@vue-flow/core/dist/theme-default.css",
    "@vue-flow/controls/dist/style.css",
    "~/assets/styles/main.css",
  ],
  app: {
    head: {
      link: [
        { rel: "icon", href: "/favicon.ico" },
        { rel: "icon", type: "image/png", sizes: "32x32", href: "/favicon-32.png" },
        { rel: "apple-touch-icon", href: "/favicon-180.png" },
      ],
    },
  },
  i18n: {
    defaultLocale: "fr",
    locales: [{ code: "fr", name: "French", file: "fr.json" }],
  },
  pinia: {
    storesDirs: ["./stores/**"],
  },
  runtimeConfig: {
    public: {
      apiBaseUrl: "https://cms.skillcraftrpg.ca",
      baseUrl: "http://localhost:3030",
      version: pkg.version,
    },
  },
  vite: {
    optimizeDeps: {
      include: [
        "@fortawesome/fontawesome-svg-core",
        "@fortawesome/free-regular-svg-icons",
        "@fortawesome/free-solid-svg-icons",
        "@fortawesome/vue-fontawesome",
        "@vue/devtools-core",
        "@vue/devtools-kit",
        "bootstrap",
        "logitar-js", // CJS
        "marked",
        "md5", // CJS
        "nanoid",
      ],
    },
    server: {
      watch: { ignored: ["**/.nuxt/**", "**/.output/**"] },
    },
  },
});
