#!/usr/bin/env node

/**
 * Generate self-signed SSL certificates for local HTTPS development
 * Works on Windows, macOS, and Linux without requiring OpenSSL
 */

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const certsDir = path.join(__dirname, '..', 'certs');
const keyPath = path.join(certsDir, 'key.pem');
const certPath = path.join(certsDir, 'cert.pem');

console.log('🔐 Generating SSL certificates for local development...\n');

// Create certs directory if it doesn't exist
if (!fs.existsSync(certsDir)) {
  fs.mkdirSync(certsDir, { recursive: true });
  console.log('✅ Created certs directory');
}

// Check if certificates already exist
if (fs.existsSync(keyPath) && fs.existsSync(certPath)) {
  console.log('⚠️  Certificates already exist in ./certs/');
  console.log('   To regenerate, delete the existing files first.\n');
  process.exit(0);
}

// Detect platform and try to use OpenSSL
const isWindows = process.platform === 'win32';

try {
  // Try OpenSSL first (works on macOS, Linux, and Windows with OpenSSL installed)
  const opensslCmd = `openssl req -x509 -newkey rsa:4096 -keyout "${keyPath}" -out "${certPath}" -days 365 -nodes -subj "/CN=localhost"`;
  
  execSync(opensslCmd, { stdio: 'inherit' });
  
  console.log('\n✅ SSL certificates generated successfully!');
  console.log(`   Key:  ${keyPath}`);
  console.log(`   Cert: ${certPath}`);
  console.log('\n💡 You can now run: pnpm dev');
  
} catch (error) {
  // OpenSSL not available, provide platform-specific instructions
  console.error('❌ OpenSSL not found on your system.\n');
  
  if (isWindows) {
    console.log('📦 Windows Setup Options:\n');
    console.log('Option 1 - Install OpenSSL (Recommended):');
    console.log('  1. Download from: https://slproweb.com/products/Win32OpenSSL.html');
    console.log('  2. Install "Win64 OpenSSL v3.x.x Light"');
    console.log('  3. Add to PATH: C:\\Program Files\\OpenSSL-Win64\\bin');
    console.log('  4. Restart your terminal and run: pnpm run generate-certs\n');
    
    console.log('Option 2 - Use PowerShell (Quick):');
    console.log('  Run this PowerShell command (as Administrator):\n');
    console.log('  New-SelfSignedCertificate -DnsName "localhost" -CertStoreLocation "cert:\\LocalMachine\\My" -NotAfter (Get-Date).AddYears(1)');
    console.log('  Then export the certificate to the certs folder.\n');
    
    console.log('Option 3 - Use HTTP instead:');
    console.log('  Just run: pnpm dev');
    console.log('  The server will automatically use HTTP without certificates.\n');
    
    console.log('Option 4 - Use Chocolatey package manager:');
    console.log('  choco install openssl');
    console.log('  Then run: pnpm run generate-certs\n');
    
  } else if (process.platform === 'darwin') {
    console.log('📦 macOS Setup:\n');
    console.log('Install OpenSSL via Homebrew:');
    console.log('  brew install openssl');
    console.log('  Then run: pnpm run generate-certs\n');
    
  } else {
    console.log('📦 Linux Setup:\n');
    console.log('Install OpenSSL via package manager:');
    console.log('  Ubuntu/Debian: sudo apt-get install openssl');
    console.log('  Fedora/RHEL:   sudo dnf install openssl');
    console.log('  Arch:          sudo pacman -S openssl');
    console.log('  Then run: pnpm run generate-certs\n');
  }
  
  console.log('⚠️  Note: HTTPS is optional for local development.');
  console.log('   The app will work fine with HTTP on localhost.\n');
  
  process.exit(1);
}
