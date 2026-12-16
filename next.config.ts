import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  // Friendly short addresses for the help page and the free sample test.
  async redirects() {
    return [
      { source: '/help', destination: '/support', permanent: false },
      { source: '/contact', destination: '/support', permanent: false },
      { source: '/free-test', destination: '/try', permanent: false },
      { source: '/sample', destination: '/try', permanent: false },
    ];
  },
  // Children's site: send strict privacy headers and no referrer.
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'Referrer-Policy', value: 'no-referrer' },
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=()' },
        ],
      },
    ];
  },
};

export default nextConfig;
