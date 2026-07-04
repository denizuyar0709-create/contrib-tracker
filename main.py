#!/usr/bin/env python3
"""
GitHub Contributor Stats
CLI tool to analyze and visualize public GitHub commit activity.
"""

import argparse
import requests
import datetime
import sys
import os
from collections import Counter
from typing import List, Dict
from fpdf import FPDF

# GitHub API endpoints
GITHUB_API = "https://api.github.com"

def get_user_info(username: str, token: str = None) -> Dict:
    """Fetches public user profile information from GitHub."""
    headers = {"Authorization": f"token {token}"} if token else {}
    headers["Accept"] = "application/vnd.github+json"
    url = f"{GITHUB_API}/users/{username}"
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()

def get_user_events(username: str, token: str = None, per_page: int = 100) -> List[Dict]:
    """
    Fetches the user's recent public events (up to 300 events / 90 days).
    Note: The GitHub API restricts public event history to the last 90 days or 300 events.
    """
    headers = {"Authorization": f"token {token}"} if token else {}
    headers["Accept"] = "application/vnd.github+json"
    events = []
    page = 1
    while True:
        url = f"{GITHUB_API}/users/{username}/events"
        params = {"per_page": per_page, "page": page}
        resp = requests.get(url, headers=headers, params=params)
        if resp.status_code != 200:
            break
        data = resp.json()
        if not data:
            break
        events.extend(data)
        if len(data) < per_page or len(events) >= 300:
            break
        page += 1
    return events[:300]

def filter_push_events(events: List[Dict]) -> List[Dict]:
    """Filters events to only include PushEvents."""
    return [e for e in events if e.get('type') == 'PushEvent']

def extract_commit_dates(push_events: List[Dict]) -> List[datetime.date]:
    """Extracts commit dates from push events."""
    dates = []
    for event in push_events:
        for commit in event.get('payload', {}).get('commits', []):
            # Commits in events payload don't always have a timestamp, 
            # if missing, we use the event creation time.
            ts = commit.get('timestamp') or event.get('created_at')
            if ts:
                # Remove Z and parse to datetime
                ts_cleaned = ts.replace('Z', '+00:00')
                try:
                    dt = datetime.datetime.fromisoformat(ts_cleaned)
                    dates.append(dt.date())
                except ValueError:
                    continue
    return dates

def get_week_label(date_obj: datetime.date) -> str:
    """Returns a string representation of the week (e.g., 'YYYY-Www')."""
    year, week, _ = date_obj.isocalendar()
    return f"{year}-W{week:02d}"

def generate_text_graph(dates: List[datetime.date]) -> str:
    """Generates a simple text-based weekly commit activity graph."""
    week_counts = Counter()
    for d in dates:
        week_counts[get_week_label(d)] += 1
    if not week_counts:
        return "No recent commit activity found in the last 90 days."
    
    # Sort weeks chronologically
    sorted_weeks = sorted(week_counts.keys())
    max_count = max(week_counts.values())
    
    lines = []
    for wk in sorted_weeks:
        count = week_counts[wk]
        bar_len = int((count / max_count) * 20) if max_count > 0 else 0
        bar = "█" * bar_len
        lines.append(f"{wk}: {count:3d} commits {bar}")
    return "\n".join(lines)

def generate_report(dates: List[datetime.date]) -> str:
    """Generates a text summary report of commit activity."""
    if not dates:
        return "No commit activity found in the public event history."
    
    total_commits = len(dates)
    unique_days = len(set(dates))
    
    # Calculate average commits per active week
    week_counts = Counter(get_week_label(d) for d in dates)
    avg_per_week = total_commits / len(week_counts) if week_counts else 0
    
    lines = [
        f"Total Commits (Last 90 days): {total_commits}",
        f"Active Days: {unique_days} days",
        f"Average Commits/Active Week: {avg_per_week:.1f}",
        "",
        "Weekly Commit Distribution:",
        generate_text_graph(dates)
    ]
    return "\n".join(lines)

def generate_pdf(username: str, user_info: Dict, report_text: str, output_path: str):
    """Generates a beautifully styled PDF report using fpdf2."""
    pdf = FPDF()
    pdf.add_page()
    
    # Title Section
    pdf.set_fill_color(26, 54, 93)  # Dark Blue
    pdf.rect(0, 0, 210, 40, 'F')
    
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("helvetica", "B", 18)
    pdf.cell(0, 10, "GitHub Contributor Stats Report", ln=True, align="C")
    pdf.set_font("helvetica", "I", 12)
    pdf.cell(0, 10, f"Generated for @{username} on {datetime.date.today().isoformat()}", ln=True, align="C")
    pdf.ln(15)
    
    # Reset text color to dark gray
    pdf.set_text_color(33, 37, 41)
    
    # User Profile Section
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(0, 10, "User Profile Summary", ln=True)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)
    
    pdf.set_font("helvetica", "", 10)
    # 2-column key-value layout
    details = [
        ("Username:", f"@{username}"),
        ("Full Name:", user_info.get("name") or "N/A"),
        ("Public Repositories:", str(user_info.get("public_repos", 0))),
        ("Followers / Following:", f"{user_info.get('followers', 0)} / {user_info.get('following', 0)}"),
        ("Bio:", user_info.get("bio") or "No bio provided."),
        ("Profile URL:", user_info.get("html_url", ""))
    ]
    
    for label, val in details:
        pdf.set_font("helvetica", "B", 10)
        pdf.cell(45, 6, label)
        pdf.set_font("helvetica", "", 10)
        pdf.cell(0, 6, val, ln=True)
    
    pdf.ln(10)
    
    # Analytics Section
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(0, 10, "Activity Analysis (Last 90 Days)", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)
    
    # Extract stats from report text
    lines = report_text.split('\n')
    stats_lines = [line for line in lines if ":" in line and "commits" not in line and "Distribution" not in line]
    
    for line in stats_lines:
        parts = line.split(":", 1)
        if len(parts) == 2:
            pdf.set_font("helvetica", "B", 10)
            pdf.cell(60, 6, parts[0].strip() + ":")
            pdf.set_font("helvetica", "", 10)
            pdf.cell(0, 6, parts[1].strip(), ln=True)
            
    pdf.ln(8)
    
    # Graph Section
    pdf.set_font("helvetica", "B", 12)
    pdf.cell(0, 10, "Weekly Activity Chart:", ln=True)
    pdf.ln(2)
    
    # Print the graph using monospace font so it renders correctly
    # Note: courier standard font supports ascii characters
    pdf.set_font("courier", "", 10)
    graph_lines = [line for line in lines if "commits" in line or "No recent" in line]
    for line in graph_lines:
        pdf.cell(0, 6, line, ln=True)
        
    # Footer disclaimer about public API limitations
    pdf.ln(15)
    pdf.set_font("helvetica", "I", 8)
    pdf.set_text_color(128, 128, 128)
    disclaimer = (
        "Note: This report is generated based on GitHub's public events API, which is "
        "restricted to the user's most recent 300 public events or events from the last 90 days. "
        "Private contributions and older events are not included."
    )
    pdf.multi_cell(0, 4, disclaimer)
    
    pdf.output(output_path)

def main():
    parser = argparse.ArgumentParser(description="GitHub Contributor Stats - Analyze public activity")
    parser.add_argument('--user', required=True, help='GitHub username to analyze')
    parser.add_argument('--token', help='Optional GitHub Personal Access Token to avoid rate limits')
    parser.add_argument('--output', help='Output file path (.txt or .pdf)')
    args = parser.parse_args()

    try:
        print(f"Fetching public data for @{args.user}...")
        user_info = get_user_info(args.user, args.token)
        print(f"User: {user_info.get('name', args.user)} ({user_info.get('public_repos')} public repos)")
        
        events = get_user_events(args.user, args.token)
        push_events = filter_push_events(events)
        dates = extract_commit_dates(push_events)
        report = generate_report(dates)
        
        print("\n=== Contribution Summary ===")
        print(report)
        
        if args.output:
            if args.output.lower().endswith('.pdf'):
                generate_pdf(args.user, user_info, report, args.output)
                print(f"\nPDF report successfully written to '{args.output}'.")
            else:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(report)
                print(f"\nText report written to '{args.output}'.")
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            print(f"Error: User '{args.user}' not found.")
        elif e.response.status_code == 403:
            print("Error: API rate limit exceeded. Please provide a GitHub Personal Access Token using --token.")
        else:
            print(f"HTTP Error occurred: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()