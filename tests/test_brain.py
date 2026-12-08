import unittest
from brain import extract_video_id, format_timestamp, build_learning_notes

class BrainTests(unittest.TestCase):
    def test_video_id_from_watch_url(self):
        self.assertEqual(extract_video_id("https://www.youtube.com/watch?v=abcdefghijk"), "abcdefghijk")

    def test_video_id_from_short_url(self):
        self.assertEqual(extract_video_id("https://youtu.be/abcdefghijk"), "abcdefghijk")

    def test_reject_invalid_url(self):
        self.assertIsNone(extract_video_id("https://example.com/not-youtube"))

    def test_timestamp(self):
        self.assertEqual(format_timestamp(3661), "01:01:01")

    def test_notes_structure(self):
        transcript = [
            {"text": "Artificial intelligence can help people learn new skills.", "start": 0, "duration": 4},
            {"text": "Artificial intelligence systems process information and identify patterns.", "start": 5, "duration": 4},
        ]
        result = build_learning_notes(transcript)
        self.assertIn("summary", result)
        self.assertIn("highlights", result)
        self.assertTrue(result["highlights"])

if __name__ == "__main__":
    unittest.main()
