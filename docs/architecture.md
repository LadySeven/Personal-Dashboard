# Application Architecture

**Status:** Supporting architecture reference  

## Technology stack

- **Frontend:** React, Next.js App Router, and TypeScript.
- **Backend API:** Python, Django, and Django REST Framework (DRF).
- **Local database:** SQLite during development.
- **Planned production database:** PostgreSQL.
- **Version control:** Git and GitHub.
- **Frontend deployment goal:** Vercel. The Django API hosting arrangement will be chosen during deployment planning.
- **IDE:** VS Code.

Vue, FastAPI, SQLAlchemy, and Alembic are not part of the current stack.

## Repository layout

- `frontend/` contains the Next.js and React application.
- `backend/` contains the Django project and REST API.
- `docs/` contains the canonical project context and supporting documentation.
- `.gitignore` excludes generated dependencies, local environments, build output, local database files, and secrets.

## Frontend organization

Next.js App Router routes and shared layouts live in `frontend/app/`.

As features are implemented, use a feature-oriented structure that supports the owner's MVVM preference:

- `components/` contains reusable interface components.
- `features/` groups code by feature, such as projects, time entries, and portfolio content.
- A feature may contain its own components, view-model logic, API calls, and TypeScript types.
- `lib/` contains shared utilities, such as API-client setup and date formatting.

Add feature folders when their features are built instead of creating empty folders in advance. Keep Next.js route files in `app/`.

### MVVM responsibilities

- **Model:** Domain data and rules. On the frontend, this includes TypeScript types and data shapes. On the backend, Django models and serializers represent and validate stored data.
- **View:** Next.js routes and React components that display data and controls.
- **ViewModel:** Frontend hooks or state modules that prepare data and actions for a view, such as filter state and form behavior.
- **Services:** Frontend API-client modules and backend integrations or business services.

Next.js does not require a strict MVVM folder structure. Use MVVM concepts where they clarify responsibilities while keeping the structure compatible with Next.js conventions.

## Backend organization

- `backend/config/` contains Django project settings and the root URL configuration.
- `backend/dashboard/` contains the initial project-tracking app, including models, serializers, API views, URL routes, and admin registration.
- Add backend service modules when a feature has business rules or integrations that need their own place.
- Keep the backend in conventional Django app structures; do not force the frontend's MVVM organization onto Django.

The initial tracked-work model centers on projects. A project can have flexible tags and a project category. A time entry belongs to a project and can have its own work category. There is no task model or task-level time logging in the initial scope.

Project progress status and publication status are separate:

- Progress: Queue, Brainstorming, In Progress, On Hold, Done.
- Publication: Draft, Published, Archived.

## Request flow

For a frontend request to the Django API:

1. A Next.js page or component uses frontend feature logic or an API-client service to make the request.
2. The request reaches a Django URL route.
3. A DRF view handles the request and applies the appropriate access rules.
4. A serializer validates incoming data or formats outgoing data.
5. Django models and the ORM read or write the configured database.
6. The DRF view returns a response to the frontend.

Keep presentation behavior in the frontend and data validation, authorization, and persistence rules in Django.

## Access and data boundaries

- There is one private administrator account: the owner.
- Public visitors do not sign in and have read-only access to explicitly published content.
- There is no public signup.
- Private operations must be protected by backend authentication and authorization. Hiding frontend controls is not sufficient.
- Public API responses must include only approved, published content and explicitly enabled public metrics.
- Do not expose raw private time entries, private notes, credentials, or unpublished project details through public endpoints.
- When authenticating a user, the backend must determine record ownership. Do not trust an owner ID supplied by the frontend.
- API validation must prevent a user from attaching tags or categories owned by another user.
- GitHub requests and credentials, when added later, must be handled by the backend. Never put secret tokens in frontend code or commit them to Git.

## GitHub integration

GitHub integration is a later phase. It will run through Django and use:

- The appropriate GitHub API to retrieve public repositories for manual selection.
- GitHub's GraphQL contribution calendar for contribution analytics.
- Manual repository import and manual metadata sync.
- Server-side caching and clear rate-limit, stale-data, and unavailable-data handling.

Imported repositories begin as draft local projects. Importing must not publish them. Metadata sync must preserve locally curated portfolio content and publication choices. GitHub contribution activity and manually logged project hours remain separate sources and produce separate weekly streaks.

## Database and migrations

Django's ORM manages database access. SQLite is the local development database until a production database is configured. PostgreSQL is the planned production database.

Database schema changes must be created as Django migrations and applied with Django's migration commands. Do not consider a model design complete until ownership, validation, relationships, and publication behavior have been reviewed.

## Deployment direction

The frontend is intended for Vercel. The Django API and PostgreSQL database need an appropriate production hosting arrangement, which remains undecided. The frontend and backend may be deployed separately and connected through configured API URLs and appropriate cross-origin settings.

Deployment planning must include HTTPS, environment-based secrets, database configuration, and server-side authorization. Hosting-provider details are deferred.

## Code documentation convention

- Add one or two brief overview comments at the top of source files.
- Give Python functions concise docstrings.
- Give TypeScript functions concise JSDoc comments, including purpose and relevant inputs or return values.
- Keep comments accurate as behavior changes.