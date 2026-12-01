import json, urllib.request
for p in ['vue', 'vue-i18n', 'vue-router', 'vite', '@vitejs/plugin-vue']:
    u = 'https://registry.npmjs.org/' + p.replace('/', '%2F') + '/latest'
    try:
        d = json.load(urllib.request.urlopen(u, timeout=20))
        print(p, 'latest=', d['version'])
    except Exception as e:
        print(p, 'ERR', e)
