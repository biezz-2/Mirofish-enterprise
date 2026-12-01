import glob, shutil, os
js = glob.glob('/home/biezz/Mirofish-enterprise/frontend/dist/assets/*.js')
data = ''.join(open(p, encoding='utf-8', errors='ignore').read() for p in js)
for s in ['Prediction Report', 'GENERATED ENTITY TYPES', 'Agen Swarm Aktif',
          'Silakan pilih dokumen', 'AES-256-GCV Vault', 'Waiting for Report Agent',
          'Daftar Langganan Webhook Aktif', 'Checkpoints WAL: Aktif']:
    print(f'{s!r}: {data.count(s)}')
print('dist size kB:', round(sum(os.path.getsize(p) for p in js) / 1024, 1))
shutil.rmtree('/home/biezz/Mirofish-enterprise/frontend/dist', ignore_errors=True)
print('dist cleaned:', not os.path.exists('/home/biezz/Mirofish-enterprise/frontend/dist'))
