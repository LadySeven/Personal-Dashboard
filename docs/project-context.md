# Personal Developer Hub

## Product Context and GitHub Integration Direction

**Status:** Supporting product context  
**Updated:** 2026-12-29

## Learning and teaching approach

The project owner is a novice developer and is building this project to learn. Teach each step patiently and in sequence. Explain the purpose of each file and function, the syntax being used, how the pieces work together, and why the chosen approach fits the project. Describe reasonable alternatives when they help clarify a decision. Avoid skipping steps or assuming prior knowledge. Keep explanations clear enough that the owner can understand and maintain the code independently.

## Purpose of this document

This document records why the project exists, its long-term direction, the GitHub integration plan, and the project's current progress.

To keep the documentation focused:

- `mvp-scope.md` defines first-release features, exclusions, and completion criteria.
- `architecture.md` defines the technology choices, software organization, and request flow.
- This document describes the wider product context and GitHub integration direction.

When one of these documents appears inconsistent with the owner's latest confirmed decision, update the affected document to match that decision.

## 1. Background and motivation

The owner is a student undertaking on-the-job training and learning software development through a long-running personal project. The product should help document real project contributions and development progress while describing OJT, education, and experience accurately.

The project should not imply credentials, employment status, or accomplishments the owner does not hold. Employer or client information, code, screenshots, datasets, and internal system details must not be published without permission.

The original idea was a personal dashboard that could also serve as a professional portfolio. It has developed into a connected product with private project management and public professional presentation. The exact first-release behavior is defined in `mvp-scope.md`.

## 2. Long-term product direction

The long-term goal is to combine project-based personal development tracking with a curated developer portfolio.

The system should let the owner learn from their own history of project work and present selected evidence of that work to visitors. The portfolio should help visitors understand the owner's projects and experience. Statistics can add context, but should not be presented as a definitive measure of skill or productivity.

The owner expects to build the product gradually. Not every long-term capability needs to be included in the first usable release. The MVP boundary and its completion criteria are recorded in `mvp-scope.md`.

## 3. Product principles

### 3.1 Represent experience accurately

Public descriptions should distinguish personal, academic, open-source, and OJT/training work where relevant. Do not present training contributions as regular employment or imply ownership of work that belongs to an employer or client.

### 3.2 Let the owner curate public content

The owner chooses which projects, details, and metrics are suitable for public presentation. Importing or recording information does not mean it is approved for publication.

### 3.3 Keep metrics understandable

Different sources measure different kinds of activity. In particular, GitHub contributions and manually logged project hours must remain separate. Do not infer hours from commits or describe either metric as a complete measure of productivity or ability.

## 4. GitHub integration direction

GitHub integration is planned for a later phase, after the core project and portfolio workflows are established. It should reduce duplicate entry where useful while leaving the owner in control of what becomes part of the portfolio.

The integration has two purposes:

1. Let the owner find and selectively import public GitHub repositories as local project records.
2. Provide GitHub contribution analytics that can be reviewed privately and selectively shared.

A GitHub repository and a portfolio project are related but distinct. A portfolio project can be created manually without a repository link. A repository should not automatically become a public portfolio item.

## 5. Repository import and curation

### 5.1 Owner workflow

The intended workflow is:

1. The owner opens an import action in the private project-management area.
2. The system retrieves the owner's public repositories.
3. The owner searches or filters the results and can see which repositories were already imported.
4. The owner selects repositories worth managing as portfolio projects.
5. Selected repositories become local draft projects.
6. The owner reviews and edits the project narrative and portfolio-specific details.
7. The owner separately chooses whether to keep the project as a draft, publish it, feature it, or archive it.

Import must never publish a repository automatically. Repositories that are practice work, experiments, or otherwise unsuitable for the portfolio should remain unimported or unpublished.

### 5.2 Imported information and local curation

Repository information may suggest or refresh fields such as:

- Stable GitHub repository ID
- Repository owner and name
- Repository URL
- Repository description
- Primary language and topics
- Homepage or demo URL
- Creation, update, and archive information where available

Portfolio-specific information remains locally curated. This includes the case-study narrative, achievements, project category, featured state, publication state, and manually logged hours.

The system should prevent importing the same repository more than once by checking its stable repository ID.

## 6. Manual repository synchronization

The owner should be able to request a metadata refresh manually. Automatic scheduled syncing, webhooks, and two-way editing are deferred.

A refresh must preserve local portfolio decisions and content. It must not overwrite a curated narrative, local accomplishments, project hours, featured state, or publication state.

The system should show when a repository was last successfully refreshed and provide clear loading and failure feedback. A rename should keep the local relationship using the stable repository ID. If a repository is deleted, made private, or otherwise becomes inaccessible, retain the local portfolio project and flag the repository link as unavailable. Do not silently delete the local project or expose previously private content.

The implementation details for GitHub credentials, backend requests, and API boundaries belong in `architecture.md`.

## 7. GitHub contribution analytics

GitHub contribution data is separate from manually logged project time. The intended contribution source is GitHub's dated contribution calendar. The owner should be able to refresh the data manually, and the system should account for caching, rate limits, and unavailable data.

Do not interpret unavailable GitHub data as a week with zero activity. Show when information is stale or unavailable so a network or API failure does not appear to break a streak.

### 7.1 Separate weekly streaks

The product has two separate weekly measures:

- **GitHub Weekly Streak:** Based on qualifying GitHub contributions.
- **Personal Development Weekly Streak:** Based only on manually logged project hours.

Never combine these into one streak. Never treat GitHub contributions as manual time entries or infer hours from commits.

### 7.2 Initial streak rules

- Weeks run Monday through Sunday.
- A GitHub week is active when it has at least one qualifying GitHub contribution.
- A personal development week is active when it has at least one valid positive-duration project time entry.
- The current streak counts backward from this week if this week is active. If this week has no activity yet, count backward from last week so an unfinished week does not immediately break a streak.
- A completed inactive week ends the streak.
- A longest streak must identify the period of available history. Do not describe a streak as all-time when the available data covers only part of the owner's history.
- Editing or deleting project time entries recalculates the personal development streak.
- Refreshing GitHub data recalculates the GitHub streak.

## 8. Public presentation of GitHub data

GitHub statistics are supplementary to the portfolio's project and experience content. The owner should control each public metric or widget independently. Keep these metrics disabled for public display until the owner has reviewed and enabled them.

Use clear labels such as **GitHub Contributions** and **Logged Project Hours**. Never imply they measure the same thing.

Do not expose raw private time entries, private notes, credentials, unpublished project details, or confidential employer/client information in public portfolio responses.

## 9. GitHub integration boundaries

The following boundaries are confirmed for the planned integration:

- Retrieve public repositories only; do not request private-repository access.
- Keep manual repository import and manual metadata refresh.
- Do not automatically publish imported repositories.
- Do not automatically sync on a schedule in the initial integration.
- Do not build two-way GitHub repository editing.
- Preserve locally curated portfolio information during metadata refresh.
- Keep GitHub contributions separate from manual project hours.
- Make public analytics opt-in for each metric or widget.

## 10. Open GitHub integration decisions

These questions remain open and should be settled when implementation reaches the relevant feature:

1. Which timezone should govern manually logged project weeks, and how should GitHub contribution dates be normalized?
2. Should a personal development streak require any positive hours, or a configurable minimum?
3. Should a GitHub active week require one contribution or a higher configurable count?
4. What history period should be shown by default? A trailing 52 weeks is an example, not a confirmed choice.
5. Which GitHub metrics should be available as public widgets?
6. How should the system label partial historical coverage?
7. Should a metadata refresh show proposed changes for approval, or update a narrow set of approved metadata fields automatically?
8. Should future-dated time entries be allowed? The initial recommendation is not to count them toward personal streaks.

## 11. Current project progress

This summary reflects the project conversation; the owner's local repository should be checked before making changes.

- The Git repository is connected to GitHub.
- The Next.js frontend scaffold and Django/DRF backend scaffold have been created.
- A basic backend API status endpoint has been implemented.
- The frontend currently has a static dashboard prototype with sample content and inactive controls.
- The frontend styling was implemented and reviewed as a prototype. Further visual work is paused while the owner prepares low-fidelity Relume wireframes.
- Next.js was upgraded to version 16.4.6, and the owner reported that `npm audit fix` completed with zero vulnerabilities.
- The owner is focusing next on backend work.
- The earlier `WorkItem` model proposal has not been approved. The current product direction is project-only time tracking, as recorded in `mvp-scope.md`.
- Project models, migrations, project APIs, time-entry APIs, and the single-owner authentication flow are not confirmed as implemented.

## 12. Related project documents

- `mvp-scope.md` owns first-release requirements and completion criteria.
- `architecture.md` owns technical structure, request flow, and code organization.
- This document owns product background, long-term direction, and detailed GitHub integration intent.

Keep each document focused on its role. When a decision changes, update the document that owns that decision and review any references to it in the other documents.