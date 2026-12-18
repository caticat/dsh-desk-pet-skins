import fs from 'node:fs'
import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const git = (...args) => execFileSync('git', args, { encoding: 'utf8' }).trim()
const skins = []
for (const id of fs.readdirSync('.').sort()) {
  if (!fs.existsSync(id + '/manifest.json')) continue
  if (!/^[a-z0-9][a-z0-9_-]{0,47}$/.test(id)) throw Error('Invalid id: ' + id)
  if (git('status', '--porcelain', '--', id)) throw Error('Commit artwork first: ' + id)
  const revision = git('log', '-1', '--format=%H', '--', id)
  const manifest = JSON.parse(git('show', revision + ':' + id + '/manifest.json'))
  if (manifest.id !== id || !manifest.version) throw Error('Check id and version: ' + id)
  const files = new Set(git('ls-tree', '-r', '--name-only', revision, '--', id).split('\n'))
  const required = 'idle-calm idle-full idle-anxious idle-critical thinking working-calm working-stressed waiting grabbed'.split(' ')
  for (const key of new Set([...required, ...Object.keys(manifest.poses)])) {
    const pose = manifest.poses[key]
    if (!(typeof pose === 'string' || pose?.body)) throw Error(id + ': missing ' + key)
    for (const file of typeof pose === 'string' ? [pose] : Object.values(pose)) {
      if (!files.has(id + '/' + file)) throw Error('Missing asset: ' + file)
    }
  }
  const thumb = fs.readFileSync('previews/' + id + '.png')
  if (thumb.length > 131072 || thumb.toString('hex', 0, 8) !== '89504e470d0a1a0a') throw Error('Invalid thumbnail: ' + id)
  const { name, description, version } = manifest
  skins.push({ id, name, description, version, revision, thumbnail: thumb.toString('base64') })
}
const body = JSON.stringify({ skins }, null, 2) + '\n'
if (!skins.length || Buffer.byteLength(body) > 4194304) throw Error('Empty or oversized catalog')
fs.writeFileSync('catalog.json', body)
console.log('Catalog:', skins.map(s => s.id + '@' + s.version).join(', '))
