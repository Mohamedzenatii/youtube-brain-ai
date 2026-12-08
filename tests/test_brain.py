import unittest
from brain import extract_video_id, format_timestamp, build_learning_notes, answer_question

class BrainTests(unittest.TestCase):
    def test_video_id_from_watch_url(self):
        self.assertEqual(extract_video_id("https://www.youtube.com/watch?v=abcdefghijk"), "abcdefghijk")

    def test_video_id_from_short_url(self):
        self.assertEqual(extract_video_id("https://youtu.be/abcdefghijk"), "abcdefghijk")

    def test_video_id_from_shorts_url(self):
        self.assertEqual(extract_video_id("https://youtube.com/shorts/abcdefghijk"), "abcdefghijk")

    def test_reject_invalid_url(self):
        self.assertIsNone(extract_video_id("https://example.com/not-youtube"))

    def test_reject_host_spoof(self):
        self.assertIsNone(extract_video_id("https://youtube.com.example.org/watch?v=abcdefghijk"))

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

    def test_question_retrieval_returns_matching_passage(self):
        transcript = [
            {"text": "Photosynthesis allows green plants to convert sunlight into chemical energy.", "start": 12, "duration": 5},
            {"text": "The water cycle includes evaporation and precipitation.", "start": 40, "duration": 5},
        ]
        matches = answer_question(transcript, "How do plants use sunlight for energy?")
        self.assertTrue(matches)
        self.assertIn("sunlight", matches[0]["text"])

    def test_question_retrieval_no_match(self):
        transcript = [{"text": "The water cycle includes evaporation and precipitation.", "start": 40, "duration": 5}]
        self.assertEqual(answer_question(transcript, "quantum computing hardware"), [])

if __name__ == "__main__":
    unittest.main()
