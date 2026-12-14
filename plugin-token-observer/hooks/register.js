const fields = ['input_tokens', 'output_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens']
const empty = () => ({ requests: 0, missing: 0, counts: Object.fromEntries(fields.map(key => [key, 0])), reported: Object.fromEntries(fields.map(key => [key, 0])), models: {} })
let totals = { main: empty(), subagents: empty(), tools: 0 }
let turns = new Map()

function record(bucket, usage, model) {
  bucket.requests++
  if (!usage) { bucket.missing++; return }
  for (const key of fields) {
    if (typeof usage[key] === 'number' && Number.isFinite(usage[key]) && usage[key] >= 0) {
      bucket.counts[key] += usage[key]
      bucket.reported[key]++
    }
  }
  const name = usage.model || model || 'unknown'
  bucket.models[name] = (bucket.models[name] || 0) + 1
}

function format(label, bucket) {
  const counts = fields.map(key => `${key}=${bucket.reported[key] ? bucket.counts[key] : 'unavailable'}${bucket.reported[key] && bucket.reported[key] < bucket.requests ? ' (partial)' : ''}`).join(' ')
  const models = Object.entries(bucket.models).map(([name, count]) => `${name}:${count}`).join(',') || 'unavailable'
  return `${label}: requests=${bucket.requests} missing_usage=${bucket.missing} ${counts} models=${models}`
}

export function register(on) {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'token-observer', description: 'Show observed token usage and tool call counts' })
    return next(e)
  })
  on('turn.step', async function* ($, e, next) {
    const result = yield* next(e)
    const group = e.agentId ? 'subagents' : 'main'
    const key = `${e.agentId || 'main'}:${e.turnId}`
    if (!turns.has(key)) turns.set(key, empty())
    record(turns.get(key), result.usage, e.model)
    record(totals[group], result.usage, e.model)
    return result
  })
  on('tool.call', async ($, e, next) => {
    totals.tools++
    return next(e)
  })
  on('turn.complete', async ($, e, next) => {
    const result = await next(e)
    const key = `${e.agentId || 'main'}:${e.turnId}`
    const turn = turns.get(key)
    if (turn) {
      $.ui.log(format(e.agentId ? 'Subagent turn' : 'Main turn', turn))
      turns.delete(key)
    }
    return result
  })
  on('command.run', { command: 'token-observer' }, async () => ({
    text: [format('Main', totals.main), format('Subagents', totals.subagents), `Observed tool calls=${totals.tools} (excludes server-side tool calls)`, 'Counters are request totals, not context occupancy or billing.'].join('\n')
  }))
}
