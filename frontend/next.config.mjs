/** @type {import('next').NextConfig} */
const backend = process.env.BACKEND_INTERNAL_URL ?? 'http://127.0.0.1:8000';
const nextConfig = {
  output: 'standalone',
  async rewrites() {
    return [
      { source: '/health', destination: `${backend}/health` },
      { source: '/api/:path*', destination: `${backend}/api/:path*` },
      { source: '/media/:path*', destination: `${backend}/media/:path*` },
    ];
  },
};
export default nextConfig;
