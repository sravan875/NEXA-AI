# Git Workflow

## Branch hierarchy

```text
main
└── dev
    ├── feature/NEXA-01-project-setup
    ├── feature/NEXA-02-database
    ├── feature/NEXA-03-flutter-setup
    ├── feature/NEXA-04-auth-backend
    ├── feature/NEXA-05-auth-frontend
    ├── feature/NEXA-06-user-profile
    └── feature/NEXA-07-dashboard
```

## Feature development

1. Fetch the remote and update the local `dev` branch.
2. Create a focused `feature/<ticket>-<short-description>` branch from the
   latest `dev`.
3. Keep changes within the feature scope and preserve unrelated work.
4. Run relevant formatting, static checks, and tests before opening a pull
   request.
5. Commit with a concise conventional-commit message, for example
   `chore: initialize NEXA AI project structure`.
6. Open a pull request targeting `dev`, summarize the change, and include
   validation results.
7. Merge only after required review and checks. Do not force-push or merge
   automatically.

## Releases

Production releases are prepared by an authorized pull request from `dev` to
`main`. Feature branches must not modify `main` directly.
