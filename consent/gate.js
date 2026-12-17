// Session-only consent. No persisted grant can re-enable a later session.
export function gate(send, storage = () => localStorage) {
  const key = 'example-withdrawal'
  const channel = new BroadcastChannel(key)
  let enabled = false
  const stop = () => { enabled = false }
  channel.onmessage = stop
  addEventListener('storage', e => {
    if (e.key === key || e.key === null) stop()
  })
  addEventListener('pagehide', stop)
  return {
    allow() { enabled = true },
    send() { if (enabled) return send() },
    withdraw() {
      stop()
      channel.postMessage('stop')
      try {
        storage().setItem(key, crypto.randomUUID())
        return true
      } catch {
        return false
      }
    }
  }
}
