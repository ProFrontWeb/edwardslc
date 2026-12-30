import { readdir, readFile } from "node:fs/promises";
import { join, relative, resolve, sep } from "node:path";

export const source = resolve("docs/2027-wireframe");
const localOrigin = "https://wireframe.invalid";

// The live site's commercial URLs use no trailing slash. Keep renamed URLs
// explicit so a redirect never guesses which new page is relevant.
export const legacyRoutes = new Map([
  ["/gallery", "/our-work"],
  ["/blog", "/resources"],
  ["/blog/spring-to-summer-lawn-care", "/resources/spring-to-summer-lawn-care"],
  ["/blog/summer-to-fall-lawn-care", "/resources/summer-to-fall-lawn-care"],
  ["/blog/winter-to-spring-lawn-care", "/resources/winter-to-spring-lawn-care"],
  ["/blogs/Winter-Lawn-Prep-Blog", "/resources/winter-lawn-prep"],
]);

export async function entries(dir = source) {
  const paths = [];
  for (const item of await readdir(dir, { withFileTypes: true })) {
    const full = join(dir, item.name);
    if (item.isDirectory()) paths.push(...await entries(full));
    else if (item.isFile()) {
      const file = relative(source, full).split(sep).join("/");
      if (item.name === "index.html" || file.startsWith("assets/")) paths.push(file);
    }
  }
  return paths.sort();
}

export function outputForSource(file) {
  // Cloudflare Pages exposes foo.html at /foo. Directory index files would
  // instead expose /foo/, causing unnecessary changes to existing indexed URLs.
  return file.endsWith("/index.html") ? file.slice(0, -"/index.html".length) + ".html" : file;
}

export function sourceForOutput(file) {
  if (file === "index.html" || file.startsWith("assets/")) return file;
  if (!file.endsWith(".html")) throw new Error("Unknown wireframe output: " + file);
  return file.slice(0, -".html".length) + "/index.html";
}

export function routeForSource(file) {
  if (file === "index.html") return "/";
  if (!file.endsWith("/index.html")) throw new Error("Not a page: " + file);
  return "/" + file.slice(0, -"/index.html".length);
}

// The review sources remain offline-browsable with relative index.html links.
// At deployment, resolve from the actual source file, then use root-relative
// clean page URLs and root-relative asset URLs. Preserve anchors/query strings.
export function deployHtml(html, file) {
  return html.replace(/\b(href|src)=(["'])([^"']*)\2/g, (all, attribute, quote, value) => {
    if (!value || /^(?:[a-z][a-z0-9+.-]*:|\/\/|#)/i.test(value)) return all;
    const url = new URL(value, localOrigin + "/" + file);
    if (url.origin !== localOrigin) return all;
    const path = url.pathname.endsWith("/index.html")
      ? url.pathname.slice(0, -"/index.html".length) || "/"
      : url.pathname;
    return attribute + "=" + quote + path + url.search + url.hash + quote;
  });
}

export async function readOutput(file) {
  const input = sourceForOutput(file);
  const contents = await readFile(join(source, input));
  return input === "index.html" || input.endsWith("/index.html")
    ? deployHtml(contents.toString("utf8"), input)
    : contents;
}

export function createRedirects(routes) {
  const pages = new Set(routes);
  const result = new Map();
  function add(from, to) {
    if (from === to || pages.has(from) || !pages.has(to)) {
      throw new Error("Unsafe redirect: " + from + " -> " + to);
    }
    if (result.has(from) && result.get(from) !== to) throw new Error("Conflicting redirect: " + from);
    result.set(from, to);
  }
  function aliases(path, to, moved) {
    if (moved) add(path, to);
    for (const suffix of ["/", ".html", "/index.html", "/index"]) add(path + suffix, to);
  }
  for (const [from, to] of legacyRoutes) aliases(from, to, true);
  for (const from of ["/index.html", "/index", "/index/"]) add(from, "/");
  for (const route of [...pages].sort()) if (route !== "/") aliases(route, route, false);
  return result;
}

export function renderRedirects(redirects) {
  return "# 2027 wireframe migration: known moved pages and URL aliases only.\n" +
    "# Keep rules with the redesigned build at launch; do not apply to the old live site.\n" +
    [...redirects].map(([from, to]) => from + " " + to + " 301").join("\n") + "\n";
}
