import datetime as dt, json, pathlib, sys, tempfile, unittest
from unittest import mock
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import agent

NOW = dt.datetime.now(dt.timezone.utc)
RSS = f"""<rss><channel><item><title>Model X launches</title><link>https://example.com/x</link>
<pubDate>{NOW.strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate><description>&lt;p&gt;An AI model with 5 sizes.&lt;/p&gt;</description></item></channel></rss>"""
ATOM = f"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Y</title><link href="https://example.com/y"/>
<updated>{NOW.isoformat()}</updated><summary>text</summary></entry></feed>"""


class T(unittest.TestCase):
    def test_parses_rss_and_atom(self):
        self.assertEqual(agent.parse_feed(RSS, "s", True, False)[0]["text"], "An AI model with 5 sizes.")
        self.assertEqual(agent.parse_feed(ATOM, "s", True, False)[0]["url"], "https://example.com/y")

    def test_invented_numbers_rejected(self):
        self.assertEqual(agent.grounded("It has 7 sizes.", "5 sizes"), agent.NOT_STATED)
        self.assertEqual(agent.grounded("It has 5 sizes.", "5 sizes"), "It has 5 sizes.")

    def test_no_repeats(self):
        items = agent.parse_feed(RSS, "s", True, False)
        self.assertEqual(len(agent.select(items + items, [])), 1)
        self.assertEqual(agent.select(items, items), [])

    def test_topic_classification(self):
        item = {"title": "A regulation for medical robotics", "what": "", "how": "", "why": ""}
        topics = agent.classify_topics(item)
        self.assertIn("Regulation", topics)
        self.assertIn("Robotics", topics)
        self.assertIn("Health", topics)

    def test_usage_cost_estimate_requires_pricing(self):
        usage = {"prompt_tokens": 1000000, "candidates_tokens": 500000}
        with mock.patch.dict("os.environ", {}, clear=True):
            self.assertIsNone(agent.estimated_cost(usage))
        with mock.patch.dict("os.environ", {
            "GEMINI_INPUT_COST_PER_1M": "0.10",
            "GEMINI_OUTPUT_COST_PER_1M": "0.40",
        }, clear=True):
            self.assertEqual(agent.estimated_cost(usage), 0.3)

    def run_main(self, fetch, key=None):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d) / "news.json"
            env = {"GEMINI_API_KEY": key} if key else {}
            with mock.patch.object(agent, "OUT", out), mock.patch.object(agent, "fetch", fetch), \
                 mock.patch.object(agent, "FEEDS", [("s", "https://f", True, False)]), \
                 mock.patch.object(agent.time, "sleep"), mock.patch.dict("os.environ", env, clear=True):
                agent.main()
            return json.loads(out.read_text())

    def test_end_to_end_with_model(self):
        reply = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(
            [{"id": 0, "what": "A model launched.", "how": "5 sizes.", "why": "Costs fell 90%."}])}]}}]})
        d = self.run_main(lambda url, *a, **k: reply if "generativelanguage" in url else RSS, "k")
        i = d["items"][0]
        self.assertEqual((i["mode"], i["how"], i["why"]), ("ai", "5 sizes.", agent.NOT_STATED))

    def test_without_key_shows_excerpt(self):
        self.assertEqual(self.run_main(lambda *a, **k: RSS)["items"][0]["mode"], "excerpt")

    def test_all_sources_down_fails_loudly(self):
        def boom(*a, **k): raise OSError
        with self.assertRaises(SystemExit):
            self.run_main(boom)


if __name__ == "__main__":
    unittest.main()
