# Personal Developer Hub — MVP Scope

**Status:** Current MVP scope  

## Purpose

Build a private project-management dashboard and a public read-only portfolio summary. The owner can manage projects and manually record project hours. Visitors can view only content the owner has explicitly chosen to publish.

The project is also a guided learning exercise for React, Next.js, TypeScript, Python, Django REST Framework, database design, Git, and deployment.

## Users and access

- The owner uses one private administrator account to manage content.
- Public signup and visitor accounts are not part of the MVP.
- Visitors can browse approved public content without signing in.
- New projects, time entries, and updates are private by default.
- Private API operations require backend authentication and authorization.
- Public API responses must contain only explicitly published information.

## MVP features

### Project management

The owner can create, edit, and archive projects.

A project can include:

- Title
- Optional description
- Optional start date and deadline
- Project category
- Zero or more flexible tags
- Progress status
- Publication status

Initial progress statuses:

- Queue
- Brainstorming
- In Progress
- On Hold
- Done

Publication status is separate from progress status:

- Draft
- Published
- Archived

A project may be In Progress and Published at the same time. Creating or importing a project does not publish it automatically.

### Project categories and tags

- Project categories describe broad groupings, such as personal, academic, OJT/training, professional, or open source.
- Tags are flexible labels the owner can assign to projects.
- Categories and tags serve different purposes and must remain separate.
- The exact initial category list and whether the owner can create categories through the dashboard remain open implementation details.

### Manual project time entries

The owner can add dated time entries directly to a project.

Each entry includes:

- Project
- Date
- Positive number of hours, including fractional hours
- Optional work category, such as development, research, learning, testing, or debugging
- Optional note

The owner can edit or delete an entry to correct mistakes. Project totals are calculated from that project's time entries.

Hours represent time recorded. They do not automatically represent a percentage of completion or skill level.

The MVP does not include task-level time entries, a start/stop timer, or a separate activity journal.

### Search, filters, and deadline context

The owner can search projects by name and filter by:

- Progress status
- Project category
- Tags
- Start date
- Deadline
- Publication status

The private dashboard can show deadline context such as days remaining, due soon, overdue, or no deadline. Any deadline details shown publicly must be part of content the owner has approved for publication.

### Public portfolio summaries

- Visitors can read selected published project summaries without signing in.
- Public project content is read-only.
- The owner chooses which projects and details to publish.
- Private project details, notes, raw time entries, and unpublished content remain private.
- Public metrics are individually controlled and off until the owner enables them.

## Technology

- Frontend: React, Next.js App Router, and TypeScript.
- Backend API: Python, Django, and Django REST Framework.
- Local development database: SQLite.
- Planned production database: PostgreSQL.
- Version control: Git and GitHub.
- Frontend deployment goal: Vercel. The Django API host will be selected later.

## Wireframe and visual work

Prepare low-fidelity Relume wireframes before further visual implementation. Use grayscale, placeholder content, and simple layout blocks to define navigation, forms, filters, page relationships, and responsive behavior.

The existing coded dashboard is a learning prototype. Review and adjust its layout after the wireframes are agreed.

## MVP completion criteria

The MVP is ready for review when:

- The owner can sign in through the single-owner admin flow.
- The owner can create, view, edit, and archive projects.
- Each project supports the agreed description, dates, category, tags, progress status, and publication status.
- The owner can add, edit, and delete dated project time entries with hours and optional work category/note.
- Project time totals are accurate.
- The owner can search and filter projects using the agreed fields.
- The private dashboard presents useful deadline context.
- Visitors can read approved published project summaries without signing in.
- Private content is not returned by public API endpoints.
- The application works at desktop and mobile-sized layouts after the approved wireframes are implemented.
- The application can be deployed using the selected frontend and backend hosting arrangements.

## Deferred from the MVP

These are part of the longer-term project direction but are not MVP completion requirements:

- GitHub repository import and metadata sync.
- GitHub contribution analytics and the separate GitHub weekly streak.
- The personal development weekly streak.
- Full portfolio content management for biography, resume, contact, experience, education, skills, and accomplishments.
- Project-hour estimates and actual-versus-estimated reporting.
- Advanced analytics and charts.
- PWA or native mobile app support.
- Automatic GitHub synchronization, webhooks, private repository access, and two-way GitHub editing.

## Excluded from the MVP

- Public signup or visitor accounts.
- Task records, task hierarchies, and task-level time logging.
- A standalone everyday activity journal.
- A start/stop timer.
- Automatic publication of projects or imported repositories.
- Public display of raw private time entries by default.