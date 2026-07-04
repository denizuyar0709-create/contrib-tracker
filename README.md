# GitHub Contributor Stats

A lightweight, robust, and professional CLI tool written in Python to fetch, analyze, and visualize a developer's public GitHub activity. It generates high-quality text reports, visual ASCII/UTF-8 weekly contribution charts, and beautifully styled PDF analytics reports.

## Features
- **User Profile Summary**: Displays key user profile details (Name, public repository count, bio, follower stats, etc.).
- **Weekly Activity Chart**: Renders a clean visual ASCII-art chart in the console representing weekly commit distribution.
- **Robust PDF Reports**: Generates styled PDF files containing user statistics and charts using `fpdf2`.
- **API Optimization**: Includes optional token support to bypass GitHub API rate limits.
- **Unit Tested**: Backed by a full suite of unit tests with mock API requests.

> [!NOTE]
> **API Limitation Disclaimer**: This tool queries the public GitHub Events API (`/users/{username}/events`). Due to GitHub API policies, this endpoint is limited to a user's most recent 300 public events or events from the last 90 days. Private repository activity is not included.

---

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Setup
1. Clone or download the repository:
   ```bash
   git clone https://github.com/yourusername/contrib-tracker.git
   cd contrib-tracker
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## Usage

Run the program by specifying a GitHub username:

```bash
python main.py --user username
```

### Save Report as Text
You can write the generated text report directly to a file:
```bash
python main.py --user username --output report.txt
```

### Generate a Beautiful PDF Report
Provide an output file path ending with `.pdf` to trigger professional PDF report generation:
```bash
python main.py --user username --output stats_report.pdf
```

### Using Personal Access Tokens
To avoid GitHub API rate limiting for anonymous requests, you can provide your GitHub Personal Access Token (PAT):
```bash
python main.py --user username --token YOUR_GITHUB_TOKEN --output stats_report.pdf
```

---

## Running Tests

The project uses `pytest` for unit testing. You can run all test assertions with:

```bash
pytest tests/
```

Or run via unittest:
```bash
python -m unittest discover tests/
```

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.