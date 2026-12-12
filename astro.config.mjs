// @ts-check
import { defineConfig } from "astro/config";

// Pages uses the same build command and dist directory for production and previews.
const reviewWireframe = process.env.CF_PAGES_BRANCH === "codex/2027-responsive-wireframe";

export default defineConfig({
  site: "https://edwardscapes.com",
  trailingSlash: "never",
  build: {
    format: "file",
  },
  ...(reviewWireframe && {
    srcDir: "./scripts/wireframe-preview",
    // Do not mix the production public assets or redirects into this static preview.
    publicDir: "./scripts/wireframe-preview/public",
  }),
});
