// Run with the official DSH filesystem provider installed in this script's module path.
import { Context } from '@deepseek-ai/cordis'
import { FileSystemSkillProvider } from '@deepseek-ai/dsh-skill-filesystem'
import { strict as assert } from 'node:assert'
import { mkdtemp, cp, mkdir, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'

const source = resolve(process.argv[2] || '.')
const root = await mkdtemp(join(tmpdir(), 'ste-dsh-'))
const cwd = join(root, 'work')
const agentsHome = join(root, 'home', '.agents')
const controller = new AbortController()
const provider = new FileSystemSkillProvider(new Context(), {
  invalidate() {}, signal: controller.signal,
}, { watch: false, dshHome: join(root, 'home', '.dsh'), agentsHome })

try {
  await mkdir(join(cwd, '.git'), { recursive: true })
  for (const [dir, origin] of [[agentsHome, 'user-agents'], [join(cwd, '.agents'), 'project-agents']]) {
    const target = join(dir, 'skills', 'asd-ste100', 'SKILL.md')
    await mkdir(join(dir, 'skills', 'asd-ste100'), { recursive: true })
    await cp(join(source, 'SKILL.md'), target)
    const result = await provider.list({ cwd })
    const item = (result.candidates ?? result).find(s => s.source === origin && s.name === 'asd-ste100')
    assert.ok(item, origin)
    assert.ok(item.invocation.userInvocable && item.invocation.modelInvocable)
    const loaded = await provider.get(item, { cwd })
    assert.match(loaded.content, /中文核心规则/)
    console.log('PASS  DeepSeek Harness provider', origin)
  }
} finally {
  controller.abort()
  await provider.dispose()
  await rm(root, { recursive: true, force: true })
}
