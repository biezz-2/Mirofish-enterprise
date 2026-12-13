#!/usr/bin/env python3
import re

with open('/home/biezz/.state/validation/audit-board-mirofish-i18n-cron/p01-audit.md', 'r', encoding='utf-8') as f:
    content = f.read()

# New Decision section conditions
new_conditions = """Syarat PASS tetap sama:
1. **F-029** — hapus 5 komponen dead code.
2. **F-030** — tetapkan scope 343 string hardcoded, ekstrak bertahap.
3. **F-036** — hapus `frontend/locales/` (atau tambah penanda identity sebelum build).
4. **F-040** — ekstrak 221 string hardcoded ke locale files (scan_hardcoded.py results).
5. **F-041** — tambahkan key step2.startMultiWorldSim ke frontend/locales/zh.json, en.json, id.json.
6. **F-042** — tambahkan terjemahan nama platform di PlatformChooser.vue (Twitter/X/Reddit/TikTok/Instagram/Facebook/Threads).
7. **F-031** — tutup PR #48, branch baru dari `main`.
8. **F-035** — `import.meta.dirname`; F-039 sisanya Dependabot."""

# Replace the old conditions (5 items) with new conditions (8 items)
# Pattern: matches "Syarat PASS tetap sama:" followed by 5 items and the blank line after
old_pattern = r'Syarat PASS tetap sama:\\n1\\. \\*\\*F-029\\*\\* — hapus 5 komponen dead code\\.\\n2\\. \\*\\*F-030\\*\\* — tetapkan scope 343 string hardcoded, ekstrak bertahap\\.\\n3\\. \\*\\*F-036\\*\\* — hapus `frontend/locales/` \\(atau tambah penanda identity sebelum build\\)\\.\\n4\\. \\*\\*F-031\\*\\* — tutup PR #48, branch baru dari `main`\\.\\n5\\. \\*\\*F-035\\*\\* — `import\\.meta\\.dirname\`; F-039 sisanya Dependabot\\.'

replacement = new_conditions

# Check if the old pattern exists
if re.search(old_pattern, content):
    content = re.sub(old_pattern, replacement, content)
    print('Replaced Decision section conditions')
else:
    print('Old pattern not found, trying alternative...')
    # Try simpler match
    if 'Syarat PASS tetap sama:' in content:
        # Find and replace just the conditions block
        lines = content.split('\n')
        new_lines = []
        i = 0
        while i < len(lines):
            if 'Syarat PASS tetap sama:' in lines[i]:
                new_lines.append('Syarat PASS tetap sama:')
                # Add the 8 new conditions
                new_lines.append('1. **F-029** — hapus 5 komponen dead code.')
                new_lines.append('2. **F-030** — tetapkan scope 343 string hardcoded, ekstrak bertahap.')
                new_lines.append('3. **F-036** — hapus `frontend/locales/` (atau tambah penanda identity sebelum build).')
                new_lines.append('4. **F-040** — ekstrak 221 string hardcoded ke locale files (scan_hardcoded.py results).')
                new_lines.append('5. **F-041** — tambahkan key step2.startMultiWorldSim ke frontend/locales/zh.json, en.json, id.json.')
                new_lines.append('6. **F-042** — tambahkan terjemahan nama platform di PlatformChooser.vue (Twitter/X/Reddit/TikTok/Instagram/Facebook/Threads).')
                new_lines.append('7. **F-031** — tutup PR #48, branch baru dari `main`.')
                new_lines.append('8. **F-035** — `import.meta.dirname`; F-039 sisanya Dependabot.')
                # Skip the old 5 conditions lines
                i += 6  # skip "Syarat PASS tetap sama:" + 5 items
                continue
            new_lines.append(lines[i])
            i += 1
        content = '\n'.join(new_lines)
        print('Replaced using alternative method')
    else:
        print('Could not find Syarat PASS section')

with open('/home/biezz/.state/validation/audit-board-mirofish-i18n-cron/p01-audit.md', 'w', encoding='utf-8') as f:
    f.write(content)

print('File written successfully')