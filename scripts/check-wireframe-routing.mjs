import assert from "node:assert/strict";
import { readFile, writeFile, access } from "node:fs/promises";
import { resolve, join } from "node:path";
import {
  entries, outputForSource, routeForSource, readOutput, createRedirects, renderRedirects, legacyRoutes,
} from "./wireframe-preview/routing.mjs";

const origin = "https://edwardscapes.com";
const publicDir = resolve("scripts/wireframe-preview/public");
const dist = resolve("dist");
const files = await entries();
const pageFiles = files.filter(x => x === "index.html" || x.endsWith("/index.html"));
const pages = new Map();
const outputs = new Set(files.map(outputForSource));
assert.equal(outputs.size, files.length, "Duplicate deployed outputs");
for (const file of pageFiles) pages.set(routeForSource(file), await readOutput(outputForSource(file)));
const redirects = createRedirects(pages.keys());
const expectedRules = renderRedirects(redirects);
if (process.argv.includes("--write")) await writeFile(join(publicDir, "_redirects"), expectedRules);
assert.equal(await readFile(join(publicDir, "_redirects"), "utf8"), expectedRules, "Regenerate _redirects after changing page routes");
assert.match(await readFile(join(publicDir, "robots.txt"), "utf8"), /^User-agent: \*$/m);
assert.match(await readFile(join(publicDir, "404.html"), "utf8"), /name="robots" content="noindex,nofollow"/);

function verifyTarget(path, fragment, label) {
  if (pages.has(path)) {
    if (fragment) assert(pages.get(path).includes('id="' + decodeURIComponent(fragment.slice(1)) + '"'), label + ": unknown fragment");
  } else {
    assert(path.startsWith("/assets/") && outputs.has(decodeURIComponent(path.slice(1))), label + ": unknown local target " + path);
  }
  assert(!redirects.has(path), label + ": points to a redirect rather than final URL");
}
function schemaLinks(value, callback) {
  if (typeof value === "string") callback(value);
  else if (Array.isArray(value)) value.forEach(x => schemaLinks(x, callback));
  else if (value && typeof value === "object") Object.values(value).forEach(x => schemaLinks(x, callback));
}
const metadataSeen = new Map([["title", new Set()], ["description", new Set()], ["H1", new Set()]]);
const coverage = new Set(["Central Virginia", ...["Lynchburg", "Forest", "Bedford", "Amherst", "Madison Heights", "Smith Mountain Lake", "Evington", "Franklin County", "Goode", "Hardy", "Huddleston", "Moneta", "Timberlake"].map(area => area + ", Virginia")]);
function uniqueMetadata(label, value, path) {
  assert(value?.trim(), "Missing " + label + " " + path);
  const normalized = value.trim().replace(/\s+/g, " ").toLowerCase();
  const seen = metadataSeen.get(label);
  assert(!seen.has(normalized), "Duplicate " + label + " " + path);
  seen.add(normalized);
}
let localLinks = 0, graphLinks = 0;
for (const [path, html] of pages) {
  const canonical = origin + path;
  // Company references use the full name or "the team"; preserve the founder's
  // personal name and the encoded full-name Maps query.
  for (const match of html.matchAll(/\bEdwards\b/g)) {
    const leading = html.slice(Math.max(0, match.index - 15), match.index);
    const trailing = html.slice(match.index + match[0].length);
    assert(/\b(?:Will|William)\s+$/.test(leading) || /^(?:\s+Landscape Group\b|\+Landscape\+Group\b)/.test(trailing),
      path + ": abbreviated company reference near " + html.slice(Math.max(0, match.index - 30), match.index + 40));
  }
  assert(html.includes('rel="canonical" href="' + canonical + '"'), "Wrong canonical " + path);
  assert.match(html, /name="robots" content="noindex,nofollow"/, "Lost preview noindex " + path);
  assert.equal((html.match(/<h1\b/g) || []).length, 1, "H1 count " + path);
  uniqueMetadata("title", html.match(/<title>([\s\S]*?)<\/title>/)?.[1], path);
  uniqueMetadata("description", html.match(/<meta name="description" content="([^"]+)"/)?.[1], path);
  uniqueMetadata("H1", html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/)?.[1], path);
  for (const [, value] of html.matchAll(/\b(?:href|src)="([^"]+)"/g)) {
    if (value.startsWith("#") && value.length > 1) {
      verifyTarget(path, value, path); localLinks++; continue;
    }
    if (/^[a-z][a-z0-9+.-]*:|^\/\/|^#$/i.test(value)) continue;
    assert(value.startsWith("/"), path + ": relative deployment link " + value);
    const url = new URL(value.replaceAll("&amp;", "&"), origin);
    verifyTarget(url.pathname, url.hash, path); localLinks++;
  }
  const graphText = html.match(/<script type="application\/ld\+json">([\s\S]+?)<\/script>/)?.[1];
  assert(graphText, "Missing schema " + path);
  const schema = JSON.parse(graphText);
  assert.equal(schema["@context"], "https://schema.org", "Invalid schema context " + path);
  assert(Array.isArray(schema["@graph"]), "Missing graph " + path);
  const graph = schema["@graph"];
  assert.equal(new Set(graph.map(node => node["@id"])).size, graph.length, "Duplicate schema node IDs " + path);
  assert(graph.every(node => node["@id"] && node["@type"]), "Incomplete graph node " + path);
  const byType = type => graph.find(node => node["@type"] === type);
  const business = byType("LocalBusiness"), website = byType("WebSite");
  const webpage = graph.find(node => node["@id"] === canonical + "#webpage");
  assert.equal(business?.["@id"], origin + "/#business", "Business ID " + path);
  assert.equal(business.telephone, "+14349422455", "Business phone " + path);
  assert.equal(business.openingHoursSpecification?.opens, "06:00:00", "Business open " + path);
  assert.equal(business.openingHoursSpecification?.closes, "19:00:00", "Business close " + path);
  assert.deepEqual(new Set(business.openingHoursSpecification.dayOfWeek), new Set(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"].map(day => "https://schema.org/" + day)), "Business days " + path);
  assert.equal(website?.["@id"], origin + "/#website", "Website ID " + path);
  assert.equal(webpage?.url, canonical, "WebPage URL " + path);
  assert.equal(webpage.isPartOf?.["@id"], website["@id"], "Website relationship " + path);
  assert.equal(webpage.publisher?.["@id"], business["@id"], "Business relationship " + path);
  assert.doesNotMatch(graphText, /"aggregateRating"\s*:/, "Unverified aggregate rating " + path);
  if (path !== "/") assert.equal(byType("BreadcrumbList")?.itemListElement?.at(-1)?.item, canonical, "Breadcrumb canonical " + path);
  if (path.startsWith("/services/")) {
    const service = byType("Service");
    assert.equal(service?.url, canonical, "Service URL " + path);
    assert.equal(service.provider?.["@id"], business["@id"], "Service provider " + path);
    assert.deepEqual(new Set(service.areaServed.map(area => area.name)), coverage, "Service coverage " + path);
  }
  if (path.startsWith("/resources/")) {
    const article = byType("BlogPosting");
    assert.equal(article?.url, canonical, "Article URL " + path);
    assert.equal(article.publisher?.["@id"], business["@id"], "Article publisher " + path);
  }
  if (path.startsWith("/our-work/")) assert.equal(webpage["@type"], "ImageGallery", "Project schema " + path);
  schemaLinks(schema, value => {
    if (!value.startsWith(origin + "/")) return;
    const url = new URL(value);
    verifyTarget(url.pathname, "", path + " schema"); graphLinks++;
  });
}

for (const [from, to] of redirects) {
  assert.notEqual(from, to);
  assert(!pages.has(from), "Redirect shadows an existing canonical route " + from);
  assert(pages.has(to), "Redirect target missing " + to);
  assert(!redirects.has(to), "Redirect chain " + from);
}
for (const [from, to] of legacyRoutes) assert.equal(redirects.get(from), to);
for (const path of ["/", "/services", "/services/landscaping", "/services/lawn-care", "/services/mowing", "/services/hardscaping", "/services/landscape-design", "/services/drainage", "/about", "/contact", "/privacy"]) assert(pages.has(path), "Missing existing priority route " + path);

if (process.argv.includes("--dist")) {
  for (const file of files) {
    const output = outputForSource(file);
    await access(join(dist, output));
    if (pageFiles.includes(file)) assert.equal(await readFile(join(dist, output), "utf8"), pages.get(routeForSource(file)), "Unexpected built page " + output);
  }
  assert.equal(await readFile(join(dist, "_redirects"), "utf8"), expectedRules);
  await access(join(dist, "robots.txt"));
  await access(join(dist, "404.html"));
}
console.log(`Wireframe routes verified: ${pages.size} canonical pages, ${redirects.size} direct 301 rules, ${localLinks} internal links/assets/fragments, ${graphLinks} structured-data URLs. Preview indexing remains disabled.`);
