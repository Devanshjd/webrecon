/** @type {import('next').NextConfig} */
const isStatic = process.env.STATIC_EXPORT === "1";

const nextConfig = {
  reactStrictMode: true,
  ...(isStatic
    ? {
        output: "export",
        images: { unoptimized: true },
        basePath: process.env.BASE_PATH || "",
        assetPrefix: process.env.BASE_PATH || undefined,
        trailingSlash: true,
      }
    : {}),
};

export default nextConfig;
