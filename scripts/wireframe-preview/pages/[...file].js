import { readdir, readFile } from "node:fs/promises";
import { join, relative, resolve, sep } from "node:path";

const source = resolve("docs/2027-wireframe");

// Serve only the generated pages and browser assets, not the README or generator.
async function entries(dir) {
  const paths = [];
  for (const item of await readdir(dir, { withFileTypes: true })) {
    const full = join(dir, item.name);
    if (item.isDirectory()) paths.push(...await entries(full));
    else if (item.isFile()) {
      const file = relative(source, full).split(sep).join("/");
      if (item.name === "index.html" || file.startsWith("assets/")) paths.push(file);
    }
  }
  return paths;
}

export async function getStaticPaths() {
  return (await entries(source)).map(file => ({ params: { file } }));
}

export async function GET({ params }) {
  return new Response(await readFile(join(source, params.file)));
}
