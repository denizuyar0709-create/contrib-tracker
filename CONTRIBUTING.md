# Contributing to GitHub Contributor Stats

First off, thank you for considering contributing to GitHub Contributor Stats! Your contribution is greatly appreciated.

## Getting Started

1. Fork the repository.
2. Clone your fork locally:
   ```bash
   git clone https://github.com/yourusername/contrib-tracker.git
   cd contrib-tracker
   ```
3. Set up a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Development Workflow

1. Create a branch off of `main`:
   ```bash
   git checkout -b feature/amazing-feature
   ```
2. Make your code changes.
3. Write/run unit tests to ensure everything works:
   ```bash
   pytest tests/
   ```
4. Commit your changes with descriptive messages:
   ```bash
   git commit -m "Add feature: detailed description of amazing feature"
   ```
5. Push to your fork:
   ```bash
   git push origin feature/amazing-feature
   ```
6. Open a Pull Request from your branch to the main repository.

## Coding Guidelines

- Keep code clean and follow standard PEP 8 formatting.
- Include descriptive docstrings and type annotations for all new classes and functions.
- Ensure new features are accompanied by appropriate unit tests.

## Reporting Issues

Use the GitHub Issues tab to submit bug reports or feature requests. Please provide clear details and steps to reproduce.