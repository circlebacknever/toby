# Shutdown

On `SIGTERM`, take the service out of rotation before closing connections. Leave time for requests and queue messages to finish before the platform kills the process.

Set a deadline for finishing in-flight work that leaves time before the platform sends `SIGKILL`, such as 25 seconds inside a 30-second limit.

1. Mark the readiness check failing so the load balancer starts removing the instance from rotation.
2. Keep accepting requests while the health-check update reaches the load balancer. Then stop accepting new connections.
3. Finish in-flight requests, flush logs and telemetry, and close database and client pools.
4. In a queue consumer, stop polling and release any unfinished messages back to the broker before exiting.

Use liveness to report whether the process loop responds. Use readiness to report whether startup finished and shutdown hasn't started.

If a shared database or downstream service slows down, keep both checks independent of that dependency. If every instance fails its check together, the load balancer can take the whole service offline.
