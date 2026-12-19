# End-to-end harnesses

Look for these files, folders, or markers to find how a repo runs tests through its real entry points.

- In JavaScript or TypeScript, look for `playwright.config`, `cypress.config`, or a test that imports `supertest`.
- In Python, look for `tests/e2e` or pytest's `e2e` or `integration` markers. For Django, check for `self.client`, DRF's `APIClient`, or pytest-django's `client` fixture.
- In Go, look for `httptest.NewServer` or a `//go:build e2e` build tag.
- In Rails, check `spec/requests` for request specs, `test/integration` for integration tests, and `test/system` or `spec/system` for system tests.
- In a mobile repo, look for `.detoxrc`, a `.maestro` folder, XCUITest, or Espresso.
- In a repo with multiple services, look for `docker-compose.test.yml`, testcontainers, or an `e2e` target in the `Makefile`.
