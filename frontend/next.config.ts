import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Transpile maplibre-gl for Next.js compatibility
  transpilePackages: ["maplibre-gl"],
};

export default nextConfig;
