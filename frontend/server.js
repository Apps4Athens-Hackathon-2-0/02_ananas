const fs = require('fs');
const path = require('path');
const next = require('next');
const http = require('http');
const https = require('https');
require('dotenv').config({ path: path.join(__dirname, '..', '.env') });

const app = next({ dev: true });
const handle = app.getRequestHandler();

const PORT = process.env.PORT || 3000;
// Check if --host flag is passed in command line arguments
const hasHostFlag = process.argv.includes('--host');
const HOST = hasHostFlag ? '0.0.0.0' : (process.env.HOST || 'localhost');

app.prepare().then(() => {
  // Check if HTTPS certificates exist
  const certsExist = fs.existsSync('./certs/key.pem') && fs.existsSync('./certs/cert.pem');
  
  if (certsExist) {
    // Use HTTPS if certificates are available
    const options = {
      key: fs.readFileSync('./certs/key.pem'),
      cert: fs.readFileSync('./certs/cert.pem'),
    };

    https.createServer(options, (req, res) => {
      handle(req, res);
    }).listen(PORT, HOST, (err) => {
      if (err) throw err;
      console.log(`✅ HTTPS Server running at https://${HOST}:${PORT}`);
      console.log('🔒 Using SSL certificates from ./certs/');
    });
  } else {
    // Fallback to HTTP if certificates are not found
    http.createServer((req, res) => {
      handle(req, res);
    }).listen(PORT, HOST, (err) => {
      if (err) throw err;
      console.log(`✅ HTTP Server running at http://${HOST}:${PORT}`);
      console.log('⚠️  No SSL certificates found in ./certs/ - using HTTP');
      console.log('💡 To use HTTPS, generate certificates with: npm run generate-certs');
    });
  }
}).catch((ex) => {
  console.error('❌ Error starting server:', ex.stack);
  process.exit(1);
});