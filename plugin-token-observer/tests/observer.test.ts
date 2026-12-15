import { expect, test } from 'claude-code/testing'

test('aggregates requests without altering streamed results and keeps subagents separate', async ($, on) => {
  on('session.start', () => ({ cwd: '/work' }))
  on('command.register', () => ({ value: undefined }))
  on('tool.call', () => ({ result: 'ok' }))
  on('turn.step', async function* ($, e) {
    yield { kind: 'text', index: 0, text: 'ok' }
    return { turnId: e.turnId, index: e.index, answer: 'ok', toolUses: [], stopReason: 'end_turn', usage: e.agentId ? null : { input_tokens: 10, output_tokens: 2, cache_read_input_tokens: 5, cache_creation_input_tokens: 1, model: 'test-model' } }
  })
  await $.session.start({ surface: 'terminal', isInteractive: true, cwd: '/work' })
  await $.tool.call({ tool: 'Read', file_path: 'example' })
  for (const agentId of [undefined, 'agent-1']) {
    const stream = $.turn.step({ turnId: 't', index: 0, model: 'test-model', messageCount: 1, agentId })
    let step = await stream.next()
    while (step.done !== true) step = await stream.next()
    expect(step.value.answer).toBe('ok')
  }
  const result = await $.command.run({ command: 'token-observer', args: '' })
  expect(result.text).toContain('Main: requests=1 missing_usage=0 input_tokens=10')
  expect(result.text).toContain('Subagents: requests=1 missing_usage=1 input_tokens=unavailable')
  expect(result.text).toContain('Observed tool calls=1')
})

test('marks partial counts and preserves the turn completion result', async ($, on) => {
  on('ui.log', () => ({ value: undefined }))
  on('turn.complete', () => ({ text: 'original' }))
  on('turn.step', async function* ($, e) {
    return { turnId: e.turnId, index: e.index, answer: 'ok', toolUses: [], stopReason: 'end_turn', usage: e.index ? null : { input_tokens: 7, output_tokens: 1 } }
  })
  for (const index of [0, 1]) {
    const stream = $.turn.step({ turnId: 't', index, model: 'test-model', messageCount: 1 })
    let step = await stream.next()
    while (step.done !== true) step = await stream.next()
  }
  const summary = await $.command.run({ command: 'token-observer', args: '' })
  expect(summary.text).toContain('input_tokens=7 (partial)')
  expect(summary.text).toContain('cache_read_input_tokens=unavailable')
  const result = await $.turn.complete({ turnId: 't', reason: 'answer', answer: 'ok', durationMs: 0, isAborted: false })
  expect(result.text).toBe('original')
})
