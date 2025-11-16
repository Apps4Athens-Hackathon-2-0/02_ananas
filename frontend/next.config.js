const withPWA = require('@ducanh2912/next-pwa').default;
const path = require('path');
require('dotenv').config({ path: path.join(__dirname, '..', '.env') });

const withPWAConfig = withPWA({
  dest: 'public',
});

/** @type {import('next').NextConfig} */
const nextConfig = {
  env: {
    NEXT_PUBLIC_GOOGLE_MAPS_API_KEY: process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY,
    NEXT_PUBLIC_BACKEND_URL: process.env.NEXT_PUBLIC_BACKEND_URL,
  },
};

module.exports = withPWAConfig(nextConfig);
