import type { NextConfig } from "next";

// The site is served from https://<user>.github.io/opdp-precheck/ (GitHub Pages project site).
// Change the base path here only; src/lib/data/paths.ts reads it from NEXT_PUBLIC_BASE_PATH.
const basePath = "/opdp-precheck";

const nextConfig: NextConfig = {
  output: "export",
  basePath,
  trailingSlash: true,
  images: { unoptimized: true },
  env: { NEXT_PUBLIC_BASE_PATH: basePath },
  reactStrictMode: true,
  poweredByHeader: false,
};

export default nextConfig;
