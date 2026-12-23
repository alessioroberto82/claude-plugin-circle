const fields = ['input_tokens', 'output_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens']
const tally = () => ({ requests: 0, counts: Object.fromEntries(fields.map(key => [key, 0])), reported: Object.fromEntries(fields.map(key => [key, 0])) })
const empty = () => ({ ...tally(), missing: 0, models: Object.create(null) })
let totals = { main: empty(), subagents: empty(), tools: 0 }
let turns = new Map()
let firstRequestAt = null

function record(bucket, usage, model) {
  bucket.requests++
  if (!usage) { bucket.missing++; return }
  const name = usage.model || model || 'unknown'
  const perModel = bucket.models[name] ||= tally()
  perModel.requests++
  for (const key of fields) {
    if (typeof usage[key] === 'number' && Number.isFinite(usage[key]) && usage[key] >= 0) {
      for (const target of [bucket, perModel]) {
        target.counts[key] += usage[key]
        target.reported[key]++
      }
    }
  }
}

function tokens(tallied) {
  return fields.map(key => `${key}=${tallied.reported[key] ? tallied.counts[key] : 'unavailable'}${tallied.reported[key] && tallied.reported[key] < tallied.requests ? ' (partial)' : ''}`).join(' ')
}

function format(label, bucket) {
  const models = Object.entries(bucket.models).map(([name, perModel]) => `${name}:${perModel.requests}`).join(',') || 'unavailable'
  return `${label}: requests=${bucket.requests} missing_usage=${bucket.missing} ${tokens(bucket)} models=${models}`
}

function breakdown(label, bucket) {
  return [format(label, bucket), ...Object.entries(bucket.models).map(([name, perModel]) => `  ${label} model ${name}: requests=${perModel.requests} ${tokens(perModel)}`)]
}

function elapsed() {
  return firstRequestAt === null ? 'unavailable' : `${Math.round((Date.now() - firstRequestAt) / 1000)}s`
}

export function register(on) {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'token-observer', description: 'Show observed token usage and tool call counts' })
    return next(e)
  })
  on('turn.step', async function* ($, e, next) {
    const startedAt = Date.now()
    const result = yield* next(e)
    firstRequestAt = Math.min(firstRequestAt ?? startedAt, startedAt)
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
    text: [...breakdown('Main', totals.main), ...breakdown('Subagents', totals.subagents), `Time since first recorded request=${elapsed()}`, `Observed tool calls=${totals.tools} (excludes server-side tool calls)`, 'Counters are request totals, not context occupancy or billing.'].join('\n')
  }))
}
