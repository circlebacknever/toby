# Visual copy

Write what the reader needs to understand the visual or use its controls.

## Check claims

For each factual claim, find the source, measurement or mechanism that supports it. If the copy says the new version is faster, give both timings under the same conditions. If the evidence is missing, leave out the comparison or say what remains unknown.

Replace generic praise with a specific behavior. Keep instructions, labels and definitions that help the intended reader. A button labeled “Run the benchmark” already says what happens next.

## Show uncertainty

- State a verified result directly.
- Keep estimates and bounds visible, such as “about 150 ms” or “at least 12 requests”.
- If the source supplies an interval, include its meaning. For example, “The estimate is 0.73 with a 95% confidence interval of 0.65 to 0.81.”
- Say what the evidence doesn't cover. For example, “The test measured warm starts only.”

Put units in the label when several values use the same unit, as in `Latency (ms)`. Retain identifiers such as `HTTP 409` as written.

## Titles and decisions

Use the subtitle for information the title leaves out. For a decision, state the action and reason in a full sentence. For example, “Approve the release because both error rates stayed below the limit.” The button can say “Approve”.

Use impersonal wording except when a judgment depends on taste. Skip exclamation points.

## Page copy

- Use the headline to say what the product does. For example, “This tool models latency during traffic spikes.”
- Describe a feature with a concrete behavior. Include test conditions with any performance claim.
- Label a button with the next action, such as “Open the example”.
- Include testimonials, audience counts or press mentions only when the visual presents those sources for inspection.

## Example

Suppose the dashboard checks response times every second. It shows an alert when the 95th percentile stays above 200 ms for 60 seconds.

“Fast insights at scale” leaves the reader guessing what triggers the alert. State the condition in the title. Use the caption to explain the measurement.

> The dashboard alerts when the 95th percentile exceeds 200 ms for a full minute.
>
> Every second, the dashboard checks how long it took to complete 95% of requests.
