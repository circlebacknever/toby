/** Run one action at a time. A second press cancels it and keeps focus on the button. */
export function bindAction(button, status, run) {
  const label = button.textContent
  let active

  function show(state, message, action) {
    status.dataset.state = state
    status.textContent = message
    button.textContent = action
  }

  button.addEventListener('click', async () => {
    if (active) {
      active.abort()
      active = null
      show('cancelled', 'Cancelled', label)
      return
    }

    const task = new AbortController()
    active = task
    show('loading', 'Loading', 'Cancel')
    try {
      await run(task.signal)
      if (task.signal.aborted) return
      show('complete', 'Up to date', label)
    } catch {
      if (task.signal.aborted) return
      show('failed', 'Update failed', 'Retry')
    } finally {
      if (active === task) active = null
    }
  })
}
