# Where everything came from

This repository is the single ElTo repository. It was made by folding the other ElTo
repositories in as top-level folders, with their commit history kept rather than flattened.
The README at the root is still the project front door; this file only explains the layout.

## Layout

| Folder | Came from | What it is |
| --- | --- | --- |
| `/` (root) | `mo12st/ElTo-Session-open` | The main line: the ElTo desktop session (Quickshell on KWin), the live ISO build, the ElTo apps and docs. This repository was that repository. |
| `elto-os/` | `mo12st/ElTo-OS`, now `mo12st/elto-os-brand` | The distribution and brand work: branding, docs, research, build evidence and scripts for the Arch + KDE Plasma image. |
| `elto-iso/` | `mo12st/ElTo-ISO` | The private ISO build repo: `iso/build.sh` (archiso build inside an Arch container), `iso/boot-test.sh` (QEMU boot test) and the manual ISO workflow. It builds from the session checkout in the root of this repository. |
| `legacy/elto-session-spike/` | `mo12st/ElTo-Session` | Archived. The early spike that the session in the root grew out of. Kept for its history, not for use. See `legacy/README.md`. |

## What the merge kept and what it could not

Every commit from every source repository is still reachable in this repository. To see a
source repository's history inside its folder:

    git log --oneline -- elto-os/
    git log --oneline -- elto-iso/
    git log --oneline -- legacy/elto-session-spike/

Each import is a real merge commit with two parents, and each source's history was rewritten
so its files live under its own folder, which is why folder history works here instead of
showing a single "import" snapshot. Content, authors, commit messages and dates are
unchanged; the commit ids are new, and the originals still exist in the source repositories.

Issues, pull requests, releases and Actions runs belong to a repository and cannot be moved
by git. They stayed where they were:

- `mo12st/ElTo-Session-open` issues and pull requests are this repository's issues and pull
  requests, because this repository is that repository, continued.
- The open issues and pull requests that were on `mo12st/ElTo-Session` (12 issues, 11 pull
  requests) and any on `mo12st/ElTo-OS` and `mo12st/ElTo-ISO` stayed on those repositories.
  Nothing was closed, deleted or archived there.

## Names

This repository is now named `ElTo-OS`. The name was already taken by the repository that
supplied `elto-os/`, so that one was renamed to `elto-os-brand` first and this one took the
name. Old URLs for both keep redirecting, and either rename can be undone in Settings.

## What does not follow the move

- **GitHub Actions workflows in subfolders do not run.** GitHub only runs workflows from
  `.github/workflows` at the repository root, so the workflows that arrived inside
  `elto-os/`, `elto-iso/` and `legacy/elto-session-spike/` sit there as files and are not
  triggered. The ISO build in particular (`elto-iso/.github/workflows/iso.yml`) has to be
  moved to the root with a path filter on `elto-iso/**`, or called from a root workflow,
  before it builds again. That is a follow-up, and it is the reason this merge lands on a
  branch first: nothing that used to run has silently stopped running on `main`.
- **Releases** do not move between repositories. None of these repositories has any.

## The source repositories

The three source repositories are unchanged and still where they were. This merge only read
them. If they are retired later, that is a separate decision, and doing it in that order
means the folders here are already proven before anything is removed.
