import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "export",
  experimental: {
    agentUpgrade: false,
  },
};

export default nextConfig;
