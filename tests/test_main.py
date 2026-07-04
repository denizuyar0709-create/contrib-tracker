import unittest
from unittest.mock import patch, MagicMock
import datetime
import requests
from main import (
    get_user_info,
    get_user_events,
    filter_push_events,
    extract_commit_dates,
    get_week_label,
    generate_text_graph,
    generate_report
)

class TestGitHubContributorStats(unittest.TestCase):

    @patch('main.requests.get')
    def test_get_user_info_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "login": "testuser",
            "name": "Test User",
            "public_repos": 10
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        info = get_user_info("testuser")
        self.assertEqual(info["login"], "testuser")
        self.assertEqual(info["name"], "Test User")
        self.assertEqual(info["public_repos"], 10)
        mock_get.assert_called_once_with("https://api.github.com/users/testuser", headers={})

    @patch('main.requests.get')
    def test_get_user_events_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"id": "1", "type": "PushEvent"},
            {"id": "2", "type": "CreateEvent"}
        ]
        mock_get.return_value = mock_response

        events = get_user_events("testuser", per_page=2)
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]["type"], "PushEvent")

    def test_filter_push_events(self):
        events = [
            {"type": "PushEvent", "id": "1"},
            {"type": "CreateEvent", "id": "2"},
            {"type": "PushEvent", "id": "3"}
        ]
        filtered = filter_push_events(events)
        self.assertEqual(len(filtered), 2)
        self.assertEqual(filtered[0]["id"], "1")
        self.assertEqual(filtered[1]["id"], "3")

    def test_extract_commit_dates(self):
        push_events = [
            {
                "type": "PushEvent",
                "payload": {
                    "commits": [
                        {"timestamp": "2026-07-04T12:00:00Z"},
                        {"timestamp": "2026-07-03T10:00:00Z"}
                    ]
                }
            },
            {
                "type": "PushEvent",
                "payload": {
                    "commits": []
                },
                "created_at": "2026-07-02T08:00:00Z"
            }
        ]
        dates = extract_commit_dates(push_events)
        self.assertEqual(len(dates), 3)
        self.assertEqual(dates[0], datetime.date(2026, 7, 4))
        self.assertEqual(dates[1], datetime.date(2026, 7, 3))
        self.assertEqual(dates[2], datetime.date(2026, 7, 2))

    def test_get_week_label(self):
        date_obj = datetime.date(2026, 7, 4)  # Saturday, Week 27 of 2026
        self.assertEqual(get_week_label(date_obj), "2026-W27")

    def test_generate_text_graph_empty(self):
        graph = generate_text_graph([])
        self.assertEqual(graph, "No recent commit activity found in the last 90 days.")

    def test_generate_text_graph_with_data(self):
        dates = [
            datetime.date(2026, 7, 4),
            datetime.date(2026, 7, 4),
            datetime.date(2026, 6, 20)
        ]
        graph = generate_text_graph(dates)
        self.assertIn("2026-W27:", graph)
        self.assertIn("2026-W25:", graph)

    def test_generate_report_empty(self):
        report = generate_report([])
        self.assertEqual(report, "No commit activity found in the public event history.")

    def test_generate_report_with_data(self):
        dates = [
            datetime.date(2026, 7, 4),
            datetime.date(2026, 7, 3),
            datetime.date(2026, 7, 2)
        ]
        report = generate_report(dates)
        self.assertIn("Total Commits (Last 90 days): 3", report)
        self.assertIn("Active Days: 3 days", report)

if __name__ == '__main__':
    unittest.main()
