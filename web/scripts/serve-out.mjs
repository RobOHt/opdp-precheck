// Serve web/out under the GitHub Pages base path, for checking the static export locally.
//   npm run build && npm run serve      ->  http://localhost:4173/opdp-precheck/
// No dependencies. PORT and BASE_PATH can be overridden with environment variables.
import { createReadStream, existsSync, statSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join, normalize, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(fileURLToPath(new URL("../out", import.meta.url)));
const base = process.env.BASE_PATH ?? "/opdp-precheck";
const port = Number(process.env.PORT ?? 4173);

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".ico": "image/x-icon",
  ".txt": "text/plain; charset=utf-8",
  ".woff2": "font/woff2",
  ".map": "application/json; charset=utf-8",
};

function send(res, status, file) {
  res.writeHead(status, { "Content-Type": TYPES[extname(file)] ?? "application/octet-stream", "Cache-Control": "no-cache" });
  createReadStream(file).pipe(res);
}

if (!existsSync(root)) {
  console.error(`No build found at ${root}. Run "npm run build" first.`);
  process.exit(1);
}

createServer((req, res) => {
  const url = new URL(req.url ?? "/", "http://localhost");
  let path = decodeURIComponent(url.pathname);
  if (path === "/" || path === base) {
    res.writeHead(302, { Location: `${base}/` });
    return res.end();
  }
  if (!path.startsWith(`${base}/`)) {
    res.writeHead(404, { "Content-Type": "text/plain" });
    return res.end(`Not found. The site is served under ${base}/`);
  }
  path = path.slice(base.length);
  const target = normalize(join(root, path));
  if (!target.startsWith(root)) {
    res.writeHead(403);
    return res.end();
  }
  let file = target;
  if (existsSync(file) && statSync(file).isDirectory()) file = join(file, "index.html");
  else if (!existsSync(file) && existsSync(`${file}.html`)) file = `${file}.html`;
  if (existsSync(file) && statSync(file).isFile()) return send(res, 200, file);
  const notFound = join(root, "404.html");
  if (existsSync(notFound)) return send(res, 404, notFound);
  res.writeHead(404);
  res.end("Not found");
}).listen(port, () => {
  console.log(`Serving ${root} at http://localhost:${port}${base}/`);
});
