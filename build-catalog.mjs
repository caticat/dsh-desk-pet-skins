// Compatibility entry point for maintainers.
import { execFileSync } from 'node:child_process'
execFileSync('python', ['-B', 'catalog.py'], { cwd: new URL('.', import.meta.url), stdio: 'inherit' })
