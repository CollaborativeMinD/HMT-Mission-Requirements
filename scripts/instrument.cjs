const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const instrument = require('istanbul-lib-instrument').createInstrumenter;
const input = fs.readFileSync(process.argv[2], 'utf8');
const names = ['graph', 'views', 'impact', 'main'];
const scripts = names.map(function(name) {
  const file = path.resolve('src/hmt_requirements/data/ui_' + name + '.js');
  return instrument({compact: false, coverageGlobalScope: 'window', coverageGlobalScopeFunc: false})
    .instrumentSync(fs.readFileSync(file, 'utf8'), file);
}).join('\n');
const csp = 'sha256-' + crypto.createHash('sha256').update(scripts).digest('base64');
const html = input.replace(/<script>[\s\S]*?<\/script>/, function() { return '<script>' + scripts + '</script>'; })
  .replace(/sha256-[A-Za-z0-9+/=]+/, csp);
fs.writeFileSync(process.argv[3], html);
