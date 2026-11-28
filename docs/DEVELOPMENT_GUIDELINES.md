# Development Guidelines

## Python

- Target Python 3.12 for the backend runtime.
- Add type hints to application functions and keep configuration separate from
  route and product logic.
- Use Pydantic models for API contracts.
- Keep FastAPI routes small and organize new capabilities by module.
- Format consistently and run Ruff and pytest before proposing changes.

## Dart and Flutter

- Follow Dart and Flutter conventions and use the formatter.
- Organize UI and state by feature; keep shared components in shared/core
  packages only when reuse is justified.
- Keep environment-specific configuration explicit and never bundle private
  credentials in the client.
- Run `dart format`, `flutter analyze`, and `flutter test` before proposing
  changes; build the target platform when its toolchain is available.

## Naming and organization

- Use `snake_case` for Python modules and functions.
- Use `PascalCase` for Dart types and `lowerCamelCase` for Dart members.
- Prefer descriptive names that match the owning feature and layer.
- Avoid premature abstractions and keep module ownership clear.

## Tests and documentation

- Add focused tests for behavior introduced or corrected.
- Document setup requirements, externally visible API behavior, and meaningful
  architecture decisions.
- Report unavailable tools or platform dependencies separately; do not claim
  checks that were not run.
