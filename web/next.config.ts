import type { NextConfig } from "next";
import path from "path";

const nextConfig: NextConfig = {
  output: "standalone",
  // monorepo-ish: parent project data root at runtime
  experimental: {
    serverActions: {
      bodySizeLimit: "2mb",
    },
    outputFileTracingRoot: path.join(__dirname, ".."),
  },
};

export default nextConfig;
