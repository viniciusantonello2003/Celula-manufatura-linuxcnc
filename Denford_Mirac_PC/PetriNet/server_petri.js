const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = 8085;
const DIR = __dirname;

const server = http.createServer((req, res) => {
  let reqPath = req.url.split('?')[0];
  if (reqPath === '/' || reqPath === '') {
    reqPath = '/Visualizador_Simulador_Celula.html';
  }
  
  const filePath = path.join(DIR, decodeURIComponent(reqPath));
  
  if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
    const ext = path.extname(filePath).toLowerCase();
    const mimeTypes = {
      '.html': 'text/html; charset=utf-8',
      '.svg': 'image/svg+xml',
      '.xml': 'application/xml',
      '.js': 'text/javascript',
      '.css': 'text/css',
      '.json': 'application/json'
    };
    const mime = mimeTypes[ext] || 'text/plain';
    res.writeHead(200, {
      'Content-Type': mime,
      'Access-Control-Allow-Origin': '*',
      'Cache-Control': 'no-cache'
    });
    fs.createReadStream(filePath).pipe(res);
  } else {
    res.writeHead(404, { 'Content-Type': 'text/plain' });
    res.end('Arquivo nao encontrado: ' + reqPath);
  }
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`[Petri Server] Servidor ativo em http://localhost:${PORT}/Visualizador_Simulador_Celula.html`);
});
