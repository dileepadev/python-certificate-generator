# Changelog

All notable changes to this project are documented in this file.

Changes are organized into the following categories:

- **Added:** New features or functionality introduced to the project.
- **Changed:** Modifications to existing functionality that do not add new features.
- **Fixed:** Bug fixes that resolve issues or correct unintended behavior.
- **Removed:** Features or components that have been removed from the project.

## [Unreleased]

- Changes for the next release are available in development branches.

## [v0.1.0] - 2026-12-31

First release.

### Added - v0.1.0

- Generate a Word file and a PDF certificate for every name, with MS Word or LibreOffice.
- Read names from a CSV or `.xlsx` file, and use any of its columns in the template.
- Options for the data file, template, output folder and engine.
- Tests, and checks on every pull request, including a real LibreOffice conversion.
- Issue and pull request templates, a code of conduct, a security policy, and guides for contributors.

### Fixed - v0.1.0

- `uv run main.py` failed on a fresh clone, because no dependencies were declared.
- Names with `&`, `<` or `>` gave broken certificates.
- Names with `/` stopped the run.
- A run without LibreOffice ended with `All done!` although no PDF was created.

<!-- e.g., -->
<!-- Unreleased -->
<!-- v2.0.0 -->
<!-- v0.1.0 -->
<!-- v0.0.1 -->

[Unreleased]: https://github.com/dileepadev/python-certificate-generator/branches
[v0.1.0]: https://github.com/dileepadev/python-certificate-generator/releases/tag/v0.1.0
