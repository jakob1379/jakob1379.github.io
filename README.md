1<div align="center">

# jakob1379.github.io The Page

  [![Deploy to gh-pages](https://github.com/jakob1379/jakob1379.github.io/actions/workflows/gh-deploy.yml/badge.svg)](https://github.com/jakob1379/jakob1379.github.io/actions/workflows/gh-deploy.yml)
  [![Website](https://img.shields.io/badge/Website-jakob1379.github.io-blue.svg)](https://jakob1379.github.io/)

</div>

This repository hosts my portfolio and blog. [Zensical](https://zensical.org/) builds the custom
portfolio template at the site root and the field notes under `/blog/`. Both surfaces share the same
visual language and are automatically deployed to GitHub Pages.

## Development Setup

### Prerequisites

- [Nix](https://nixos.org/download/) (for reproducible development environment)
- [Git](https://git-scm.com/)

### Getting Started

1. Clone the repository:

   ```bash
   git clone https://github.com/jakob1379/jakob1379.github.io.git
   cd jakob1379.github.io
   ```

2. Enter the Nix development shell:

   ```bash
   nix develop
   ```

   This will provide all necessary tools (uv, pre-commit, etc.) and install the generated git hooks.

3. Install Python dependencies:

   ```bash
   uv sync
   ```

### Local Development

- **Serve the site locally**:

  ```bash
  poe serve
  ```

  The site will be available at <http://localhost:8888>

- **Build the site**:

  ```bash
  poe build
  ```

This generates the complete static site in `site/`: the portfolio at `/` and the Zensical blog at
`/blog/`.

The CV step needs network access the first time: RenderCV downloads its Typst packages from
`packages.typst.org`.

- **Build with minification** (production):

  ```bash
  poe build_prod
  ```

## Adding Blog Posts

1. Create a new Markdown file in `docs/blog/posts/` with the following frontmatter:

   ```yaml
   ---
   authors:
    - jsg
   date: YYYY-MM-DD
   ---
   ```

2. Write your content using Markdown with Zensical extensions (admonitions, tabs, etc.).

3. The post will automatically appear in the blog index.

## Quality Assurance

### Pre-commit Hooks

This repository uses pre-commit hooks to ensure code quality. Hooks run automatically on `git commit` and check for:

- Secret leakage (gitleaks)
- Markdown linting
- YAML/TOML syntax
- Spell checking

To run hooks manually:

```bash
nix develop -c pre-commit run --all-files
```

### CI/CD Pipeline

The GitHub Actions workflow (`gh-deploy.yml`):

1. Builds the CV (RenderCV)
2. Builds the Zensical site
3. Minifies the HTML pages, including the CSS and JS inside them
4. Deploys to GitHub Pages

Build artifacts are cached between runs for faster deployments.

## Deployment

Deployment happens automatically when changes are pushed to the `main` branch. GitHub Actions
publishes the built `site/` folder. The `gh-pages` branch is not used.

## Project Structure

```bash
├── docs/                   # Zensical field-note content and shared site assets
│   ├── blog/               # Blog posts
│   ├── stylesheets/        # Custom CSS
│   └── javascripts/        # Custom JavaScript
├── includes/               # Generated charts and tables that posts pull in
├── tools/                  # Scripts that generate them
├── cv/                     # CV source (YAML) and RenderCV configuration
├── overrides/              # Zensical templates, including the custom portfolio homepage
├── pyproject.toml          # Python dependencies and Poe tasks
├── zensical.toml           # Zensical configuration
└── flake.nix               # Nix development environment
```

## Contributing

Found a typo or have a suggestion? Feel free to open an issue or submit a pull request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
