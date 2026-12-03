const https = require('https');
const pkgs = ['vue-i18n', 'vite', 'vue-router', '@vitejs/plugin-vue'];
(async () => {
  for (const p of pkgs) {
    const j = await new Promise((res, rej) => {
      https.get('https://registry.npmjs.org/' + p, r => {
        let s = '';
        r.on('data', d => s += d);
        r.on('end', () => res(JSON.parse(s)));
      }).on('error', rej);
    });
    const latest = j['dist-tags'].latest;
    console.log(p, 'latest', latest, 'published', j.time[latest]);
  }
})();
