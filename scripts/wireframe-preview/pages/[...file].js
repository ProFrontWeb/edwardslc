import { entries, outputForSource, readOutput } from "../routing.mjs";

// Publish pages and browser assets only. HTML responses use the same clean
// extensionless URL convention as the live site.
export async function getStaticPaths() {
  return (await entries()).map(file => ({ params: { file: outputForSource(file) } }));
}

export async function GET({ params }) {
  const body = await readOutput(params.file);
  return new Response(body, typeof body === "string"
    ? { headers: { "Content-Type": "text/html; charset=utf-8" } }
    : undefined);
}
