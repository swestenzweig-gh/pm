import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "export",
  // Export /login as login/index.html so FastAPI's StaticFiles can serve it.
  trailingSlash: true,
  experimental: {
    agentUpgrade: false,
  },
};

export default nextConfig;
