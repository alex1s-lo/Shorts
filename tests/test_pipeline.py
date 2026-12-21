"""Tests : python -m unittest discover tests   (ffmpeg requis pour les tests de rendu)"""
from unittest import mock
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="shorts_test_"))
os.environ["SHORTS_DIR"] = str(TMP / "work")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "pc"))

from shorts import brief, catalog, prioritize, queue, seasons  # noqa: E402

HAS_FFMPEG = shutil.which("ffmpeg") is not None


class TestQueue(unittest.TestCase):
    def test_cycle(self):
        q = TMP / "q.json"
        queue.add("abc", "note", path=q)
        queue.add("abc", "doublon", path=q)
        self.assertEqual(len(queue.load(q)), 1)
        queue.set_state("abc", "downloaded", path=q)
        self.assertEqual(queue.with_state("downloaded", path=q)[0]["id"], "abc")
        with self.assertRaises(ValueError):
            queue.set_state("abc", "nimporte", path=q)


class TestEnglish(unittest.TestCase):
    def test_french_blocked(self):
        b = brief.normalize({"id": "x", "source": "x.mp4", "segments": [{"start": 0, "end": 10}],
                             "hook": {"text": "Mon premier top 1 en 2018"}, "title": "Fortnite 2018"})
        self.assertTrue(any("anglais" in e for e in brief.check(b)[0]))
        b2 = brief.normalize({**b, "texts": [], "hook": {"text": "My first win in 2018"}})
        self.assertFalse(any("anglais" in e for e in brief.check(b2)[0]))


class TestChrono(unittest.TestCase):
    def test_oldest_first(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            q = Path(d) / "q.json"
            queue.add("recent", path=q)
            cat = [{"id": "recent", "upload_date": "2019-08-01"},
                   {"id": "old", "upload_date": "2018-01-05"},
                   {"id": "older", "upload_date": "2017-12-20"},
                   {"id": "mid", "upload_date": "2018-06-30"}]
            with mock.patch.object(catalog, "load", return_value=cat):
                added = queue.chrono(2, path=q)
            self.assertEqual(added, ["older", "old"])
            self.assertEqual([i["id"] for i in queue.load(q)], ["older", "old", "recent"])


class TestCatalog(unittest.TestCase):
    def test_merge_keeps_known_values(self):
        m = catalog.merge([{"id": "a", "title": "T", "views": 5}], [{"id": "a", "title": None, "upload_date": "2018-05-01"}])
        self.assertEqual(m[0], {"id": "a", "title": "T", "views": 5, "upload_date": "2018-05-01"})

    def test_csv_dates(self):
        import catalog as pc_catalog
        self.assertEqual(pc_catalog.parse_date("5 mars 2018"), "2018-03-05")
        self.assertEqual(pc_catalog.parse_date("Mar 5, 2018"), "2018-03-05")
        self.assertEqual(pc_catalog.parse_date("2019-07-03T10:00:00Z"), "2019-07-03")
        self.assertIsNone(pc_catalog.parse_date("n'importe quoi"))


class TestSeasons(unittest.TestCase):
    def test_lookup(self):
        self.assertEqual(seasons.season_for(date(2018, 5, 20))[0], "C1S4")
        self.assertEqual(seasons.season_for(date(2017, 12, 14))[0], "C1S2")
        self.assertIsNone(seasons.season_for(date(2016, 1, 1)))
        self.assertEqual(seasons.label(date(2018, 5, 20)), "Season 4 · May 2018")

    def test_no_gaps_chapter1(self):
        s = [x for x in seasons.SEASONS if x[0].startswith("C1")]
        for a, b in zip(s, s[1:]):
            self.assertLessEqual((b[2] - a[3]).days, 1, f"trou entre {a[0]} et {b[0]}")


class TestPrioritize(unittest.TestCase):
    def test_nostalgia_beats_recent(self):
        old = {"id": "1", "title": "Mon premier top 1 solo", "upload_date": "2018-03-02", "duration": 600}
        new = {"id": "2", "title": "partie chill", "upload_date": "2022-03-02", "duration": 600}
        self.assertGreater(prioritize.score(old)[0], prioritize.score(new)[0])
        self.assertIn("mode Thanos (+3)", prioritize.score({"id": "3", "title": "THANOS !!"})[1])


class TestBrief(unittest.TestCase):
    base = {"id": "X", "source": "X.mp4", "series": "souvenir", "title": "t",
            "segments": [{"start": 10, "end": 20}, {"start": 30, "end": 32, "speed": 0.5, "hold": 1}],
            "hook": {"text": "Hook", "until": 2}, "end_question": "Did you play back then?"}

    def test_timeline_and_shortcuts(self):
        b = brief.normalize(self.base)
        self.assertAlmostEqual(b["_total"], 10 + 4 + 1)
        self.assertEqual(b["texts"][0]["style"], "hook")
        self.assertEqual(b["texts"][-1]["start"], 15 - 2.5)
        self.assertEqual(brief.check(b)[0], [])

    def test_segment_labels(self):
        b = brief.normalize({**self.base, "segments": [{"start": 0, "end": 4, "label": "#2"},
                                                        {"start": 10, "end": 12, "speed": 0.5, "label": "#1"}]})
        labels = [t for t in b["texts"] if t["text"].startswith("#")]
        self.assertEqual([(t["start"], t["end"]) for t in labels], [(0, 4), (4, 8)])

    def test_errors(self):
        b = brief.normalize({**self.base, "segments": [{"start": 5, "end": 4}], "layout": "x"})
        err, _ = brief.check(b)
        self.assertTrue(any("fin <= début" in e for e in err))
        self.assertTrue(any("layout" in e for e in err))

    def test_duplicate_hook(self):
        a = brief.normalize({**self.base, "short": "X_01"})
        b = brief.normalize({**self.base, "short": "X_02", "title": "autre"})
        self.assertTrue(any("hook identique" in e for e in brief.check(b, [a])[0]))

    def test_music_over_60s(self):
        b = brief.normalize({**self.base, "segments": [{"start": 0, "end": 70}], "music": {"file": "x.mp3"}})
        self.assertTrue(any("60 s" in e for e in brief.check(b)[0]))

    def test_title_warnings(self):
        from shorts.titles import title_warnings
        self.assertEqual(title_warnings("The Fortnite Thanos mode (May 2018)"), [])
        self.assertTrue(title_warnings("TOP 1 !!! #fortnite"))

    def test_snap_to_beat(self):
        b = brief.normalize({**self.base, "beat": {"bpm": 120}, "sound_in_app": "x",
                             "segments": [{"start": 0, "end": 3.2}, {"start": 10, "end": 11.9}, {"start": 20, "end": 22}]})
        cuts = [b["segments"][0]["end"] - 0, (b["segments"][0]["end"]) + (b["segments"][1]["end"] - 10)]
        for c in cuts:  # chaque coupe tombe sur un multiple de 0,5 s
            self.assertAlmostEqual(c * 2, round(c * 2), places=2)

    def test_dead_time_warning(self):
        b = brief.normalize({**self.base, "segments": [{"start": 0, "end": 12}], "end_question": None})
        self.assertTrue(any("rien ne change" in w for w in brief.check(b)[1]))
        b2 = brief.normalize({**b, "zooms": [{"at": 3.5}, {"at": 7}], "sfx": [{"at": 10, "type": "hit"}]})
        self.assertFalse(any("rien ne change" in w for w in brief.check(b2)[1]))

    def test_devine_badge(self):
        b = brief.normalize({**self.base, "series": "devine", "badge": "Season 4"})
        self.assertTrue(any("devine" in e for e in brief.check(b)[0]))


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg absent")
class TestRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from shorts.config import SOURCES
        SOURCES.mkdir(parents=True, exist_ok=True)
        cls.src = SOURCES / "SYN.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:d=20",
                        "-f", "lavfi", "-i", "sine=f=300:d=20", "-shortest", "-c:v", "libx264", "-preset",
                        "ultrafast", "-c:a", "aac", str(cls.src)], check=True)
        import render
        cls._usage = mock.patch.object(render, "USAGE", TMP / "usage.json")
        cls._usage.start()

    @classmethod
    def tearDownClass(cls):
        cls._usage.stop()

    def test_timed_hide(self):
        out = self._render({"hide": [{"x": 0, "y": 0, "w": 0.3, "h": 0.2},
                                     {"x": 0.3, "y": 0.4, "w": 0.3, "h": 0.2, "start": 1, "end": 2}],
                            "short": "SYN_hide"})
        self.assertTrue(out.exists())

    def _render(self, extra):
        import render
        p = TMP / f"SYN_{len(extra)}.json"
        p.write_text(json.dumps({"id": "SYN", "source": "SYN.mp4", "series": "moment", "title": f"t{len(extra)}",
                                 "segments": [{"start": 2, "end": 6}, {"start": 8, "end": 9, "speed": 0.5, "hold": 0.5}],
                                 "hook": {"text": f"A hook long enough to need two lines {len(extra)}"},
                                 **extra}), "utf-8")
        out = render.render(p, draft=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                    "csv=p=0", str(out)], capture_output=True, text=True).stdout)
        self.assertAlmostEqual(dur, 4 + 2 + 0.5, delta=0.15)
        self.assertTrue(out.with_suffix(".jpg").exists())
        return out

    def test_versus(self):
        import render
        from shorts import brief
        p = TMP / "SYN_vs.json"
        p.write_text(json.dumps({"id": "SYN", "source": "SYN.mp4", "series": "disparu", "layout": "versus",
                                 "versus": {"top": "SEASON 3", "bottom": "SEASON 5"},
                                 "segments": [{"start": 1, "end": 5, "track": "top"},
                                              {"start": 10, "end": 12, "track": "bottom"},
                                              {"start": 14, "end": 15, "track": "bottom", "hold": 0.5}],
                                 "hook": {"text": "Same spot, two seasons"}}), "utf-8")
        b = brief.load(p)
        self.assertEqual(b["_total"], 4.0)  # la piste la plus longue
        err, _ = brief.check(b)
        self.assertEqual(err, [])
        bad = dict(b, segments=[dict(s, track="top") for s in b["segments"]])
        self.assertTrue(any("versus" in e for e in brief.check(bad)[0]))
        out = render.render(p, draft=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                    "csv=p=0", str(out)], capture_output=True, text=True).stdout)
        self.assertAlmostEqual(dur, 4.0, delta=0.15)

    def test_blur_clean(self):
        self._render({"zooms": [{"at": 1, "dur": 0.5}], "badge": "Season 4 · May 2018"})

    def test_pro_effects(self):
        self._render({"zooms": [{"at": 1, "dur": 0.5}], "shakes": [{"at": 2.5}], "flashes": [4.0],
                      "auto_sfx": True, "sfx": [{"at": 0.1, "type": "riser"}, {"at": 5, "type": "ding"}],
                      "texts": [{"text": "native tiktok text", "start": 1, "end": 3, "style": "tiktok"},
                                {"text": "context", "start": 3, "end": 5, "style": "label", "pos": "bottom"}],
                      "caption_style": "pop", "captions": [{"text": "no way", "start": 4, "end": 4.6}],
                      "narration": [{"text": "Goodbye old friend, see you", "start": 0.2, "end": 2.2}]})

    def test_music_integrated(self):
        """Musique libre intégrée au fichier (choix du 14/12) : l'ambiance -> une piste du catalogue."""
        from unittest import mock
        import render
        from shorts.config import MUSIC
        MUSIC.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=440:d=30", str(MUSIC / "Dreamer.mp3")],
                       check=True)
        with mock.patch.object(render, "USAGE", TMP / "usage.json"):
            out = self._render({"music": {"mood": "nostalgie"}, "short": "SYN_music"})
            self.assertTrue(out.exists())
            self.assertIn("Dreamer.mp3", (TMP / "usage.json").read_text())

    def test_fill_vhs(self):
        self._render({"layout": "fill", "look": "vhs", "game_crop": {"x": 0.1, "w": 0.9},
                      "badge": {"text": "Season 4", "vhs_date": "MAY. 14 2018"},
                      "captions": [{"text": "word word word", "start": 1, "end": 2}]})

    def test_source_without_audio(self):
        from shorts.config import SOURCES
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:d=12",
                        "-c:v", "libx264", "-preset", "ultrafast", str(SOURCES / "MUTE.mp4")], check=True)
        import render
        p = TMP / "MUTE_01.json"
        p.write_text(json.dumps({"id": "MUTE", "source": "MUTE.mp4", "series": "moment", "title": "muet",
                                 "segments": [{"start": 1, "end": 5, "hold": 1}], "hook": {"text": "no sound"}}))
        self.assertTrue(render.render(p, draft=True).exists())

    def test_music_and_voice(self):
        from shorts.config import MUSIC, VOICE
        MUSIC.mkdir(parents=True, exist_ok=True)
        VOICE.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=500:d=3", str(MUSIC / "m.mp3")],
                       check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=900:d=2",
                        str(VOICE / "vo2.m4a")], check=True)
        # musique plus courte que le Short : elle doit boucler
        self._render({"music": {"file": "m.mp3", "volume": 0.2, "source": "test"},
                      "voiceover": {"file": "vo2.m4a", "at": 1}, "a": 1, "b": 2, "c": 3})

    def test_voice_removed_and_name_blurred(self):
        from unittest import mock
        from shorts import voice

        def fake_remove(src, start, dur, out):  # simule Demucs : son du passage, plus bas
            out.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", str(src),
                            "-vn", "-af", "volume=0.5", "-ar", "44100", str(out)], check=True)
            return out
        with mock.patch.object(voice, "available", return_value=True), \
                mock.patch.object(voice, "remove", side_effect=fake_remove) as rm:
            from shorts.config import MUSIC
            MUSIC.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=500:d=3",
                            str(MUSIC / "m2.mp3")], check=True)
            for f in (TMP / "work" / "cache").glob("novoice_*"):  # un test précédent a pu mettre en cache (vrai Demucs)
                f.unlink()
            self._render({"music": {"file": "m2.mp3", "source": "test"}, "hide": [{"x": 0, "y": 0, "w": 0.3, "h": 0.2},
                          {"x": 0.7, "y": 0.8, "w": 0.3, "h": 0.2}], "q": 1, "r": 2, "s": 3, "t": 4})
            self.assertEqual(rm.call_count, 2)
        b = brief.normalize({"id": "x", "source": "x.mp4", "segments": [{"start": 0, "end": 9}]})
        self.assertEqual(b["voice"], "remove")
        self.assertTrue(b["hide"])

    def test_montage_multi_sources(self):
        from shorts.config import SOURCES
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=30:d=8",
                        "-f", "lavfi", "-i", "sine=f=200:d=8", "-shortest", "-c:v", "libx264", "-preset",
                        "ultrafast", "-c:a", "aac", str(SOURCES / "SYN2.mp4")], check=True)
        out = self._render({"voice": "mute", "sound_in_app": "test", "badge": "2018",
                            "segments": [{"start": 2, "end": 6}, {"id": "SYN2", "start": 1, "end": 2, "speed": 0.5,
                                                                   "hold": 0.5, "label": "6:05 PM · drop"}]})
        self.assertTrue(out.exists())

    def test_voiceover(self):
        from shorts.config import VOICE
        VOICE.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=900:d=2",
                        str(VOICE / "vo.m4a")], check=True)
        self._render({"voiceover": {"file": "vo.m4a", "at": 0.5}, "x": 1, "y": 2})


class TestStatsAndQC(unittest.TestCase):
    def test_opening_problems(self):
        import qc
        bad = qc.opening_problems(0.02, 0.0, -60.0)
        self.assertEqual(len(bad), 3)  # noir, figé, muet : le début des Shorts nostalgie qui ont raté
        self.assertEqual(qc.opening_problems(0.4, 0.05, -3.0), [])
        self.assertEqual(len(qc.opening_problems(0.4, 0.05, None)), 0)

    def test_narration_word_by_word(self):
        import render
        from shorts import brief
        b = {"narration": [{"text": "Goodbye Tilted Towers, you were the best", "start": 1, "end": 4}]}
        t = render.narration_texts(b)
        self.assertEqual([x["text"] for x in t], ["Goodbye Tilted Towers,", "you were the best"])
        self.assertAlmostEqual(t[0]["start"], 1)
        self.assertAlmostEqual(t[-1]["end"], 4, places=2)
        self.assertTrue(all(a["end"] <= c["start"] + 1e-6 for a, c in zip(t, t[1:])))
        nb = brief.normalize({"id": "x", "source": "x.mp4", "title": "Fortnite 2018 test",
                              "segments": [{"start": 0, "end": 6}],
                              "narration": [{"text": "one two three four five six seven eight nine ten", "start": 0, "end": 2},
                                            {"text": "Bonjour les amis", "start": 3, "end": 5}]})
        err, warn = brief.check(nb)
        self.assertTrue(any("trop rapide" in w for w in warn))
        self.assertTrue(any("narration en français" in e for e in err))

    def test_stats_fill_48h_and_7d(self):
        from datetime import date as d
        from unittest import mock
        import stats
        from shorts import learn
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            res = t / "results.csv"
            with mock.patch.object(stats, "PUBLISHED", t / "pub.csv"), \
                    mock.patch.object(stats, "HISTORY", t / "hist.csv"), mock.patch.object(stats, "RESULTS", res):
                stats.add("X_01", "https://youtube.com/shorts/abc", "2026-12-01")
                stats.update(d(2026, 12, 3), fetcher=lambda u: {"views": 1500, "likes": 80, "comments": 9})
                stats.update(d(2026, 12, 8), fetcher=lambda u: {"views": 9000, "likes": 300, "comments": 20})
                row = learn.load(res)[0]
        self.assertEqual((row["views_48h"], row["views_7d"]), (1500, 9000))

    def test_planche_coverage(self):
        from unittest import mock
        import planche
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "V").mkdir()
            for n in ("detail_10-29.5", "detail_30-49.5"):
                (d / "V" / f"{n}.jpg").write_text("x")
            with mock.patch.object(planche, "ANALYSIS", d):
                self.assertTrue(planche.covered("V", 12, 49))
                self.assertFalse(planche.covered("V", 12, 55))
                self.assertFalse(planche.covered("V", 5, 20))

    def test_still_stretches(self):
        import qc
        m = [0.05] * 10 + [0.001] * 40 + [0.05] * 10
        self.assertEqual(qc.still_stretches(m), [(1.0, 5.0)])


class TestScroll(unittest.TestCase):
    def test_pepites_and_rising_sounds(self):
        from datetime import date as d
        from unittest import mock
        import scroll
        today = d(2026, 12, 13)
        big = scroll.score({"url": "u1", "views": 3_000_000, "followers": 5_000_000, "upload_date": "20261203",
                            "duration": 20, "sound": "Song A"}, today)
        small = scroll.score({"url": "u2", "views": 400_000, "followers": 2_000, "upload_date": "20261208",
                              "duration": 15, "sound": "Song B"}, today)
        old = scroll.score({"url": "u3", "views": 9_000_000, "followers": 1_000, "upload_date": "20240101",
                            "duration": 15, "sound": "Song B"}, today)
        self.assertEqual(small["outlier"], 200.0)
        hot = scroll.pick([big, small, old], days=21, k=2)
        self.assertEqual([h["url"] for h in hot], ["u2", "u1"])  # la petite chaîne qui explose passe devant
        with tempfile.TemporaryDirectory() as t, mock.patch.object(scroll, "VEILLE", Path(t)):
            (Path(t) / "2026-12-06.json").write_text(json.dumps({"sounds": {"Song A": 1}}))
            out = scroll.report([big, small, old], [{"title": "x", "niche": True}], hot, today).read_text("utf-8")
        self.assertIn("| Song B | 2 | 0 | NOUVEAU |", out)
        self.assertIn("| Song A | 1 | 1 | stable |", out)


class TestOutliers(unittest.TestCase):
    RSS = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns:media="http://search.yahoo.com/mrss/"
 xmlns="http://www.w3.org/2005/Atom">
 <entry><yt:videoId>abc123</yt:videoId><title>Goodbye Tilted</title><published>2026-12-10T18:00:00+00:00</published>
  <media:group><media:community><media:statistics views="912345"/></media:community></media:group></entry>
 <entry><yt:videoId>def456</yt:videoId><title>Old map</title><published>2026-12-01T18:00:00+00:00</published>
  <media:group><media:community><media:statistics views="12000"/></media:community></media:group></entry>
</feed>"""

    def test_rss_fallback(self):
        from unittest import mock
        import scroll
        r = scroll.parse_rss(self.RSS)
        self.assertEqual(r[0], {"id": "abc123", "title": "Goodbye Tilted", "published": "2026-12-10", "view_count": 912345})
        fail = subprocess.CompletedProcess([], 1, "", "HTTP Error 404")
        with mock.patch.object(scroll.study, "ytdlp", return_value=fail), \
                mock.patch.object(scroll, "channel_rss", return_value=r):
            self.assertEqual(len(scroll.channel_shorts("https://www.youtube.com/channel/UCx", 20, None)), 2)

    def test_channel_outliers(self):
        import scroll
        ents = [{"id": str(i), "view_count": v} for i, v in
                enumerate([900_000, 12_000, 10_000, 15_000, 8_000, 11_000, 9_000, 400_000, 13_000, 10_500])]
        outs = scroll.channel_outliers(ents, recent=5)
        self.assertEqual([o["id"] for o in outs], ["0"])  # 400 k est vieux (au-delà des 5 derniers)
        self.assertGreater(outs[0]["channel_ratio"], 50)
        self.assertEqual(scroll.channel_outliers(ents[:3]), [])  # trop peu de Shorts pour juger


class TestAudio(unittest.TestCase):
    def test_tempo_and_cuts_on_beat(self):
        import numpy as np
        from shorts import audio
        env = np.zeros(int(audio.FPS * 12))
        for k in range(24):  # une attaque toutes les 0,5 s = 120 BPM
            env[int(round(k * 0.5 * audio.FPS))] = 1.0
        bpm, beats = audio.tempo_beats(env)
        self.assertAlmostEqual(bpm, 120, delta=2)
        self.assertTrue(all(min(abs(c - b) for b in beats) < 0.05 for c in (1.0, 2.0, 5.5)))
        self.assertEqual(audio.tempo_beats(np.zeros(1000)), (None, []))


class TestMusique(unittest.TestCase):
    def test_choose_least_used(self):
        from shorts import musique
        tracks = [{"file": "a.mp3", "moods": ["nostalgie"]}, {"file": "b.mp3", "moods": ["nostalgie", "chill"]},
                  {"file": "c.mp3", "moods": ["fun"]}]
        self.assertEqual(musique.choose("nostalgie", {"a.mp3": 2, "b.mp3": 0}, tracks=tracks)["file"], "b.mp3")
        self.assertEqual(musique.choose("fun", tracks=tracks)["file"], "c.mp3")
        self.assertIsNone(musique.choose("epique", tracks=tracks))
        self.assertIsNone(musique.choose("nostalgie", available={"c.mp3"}, tracks=tracks))
        cat = musique.catalog()
        self.assertTrue(cat and all(t["credit"] and t["license"] for t in cat))


class TestPolicy(unittest.TestCase):
    def test_reward_relative_to_channel(self):
        from shorts import policy
        rows = [{"short": f"s{i}", "platform": "youtube", "published": f"2027-01-{i + 1:02d}", "views_48h": 1000,
                 "viewed_pct": None, "avg_view_pct": None, "comments": None} for i in range(5)]
        rows.append({"short": "big", "platform": "youtube", "published": "2027-01-09", "views_48h": 2000,
                     "viewed_pct": None, "avg_view_pct": None, "comments": None})
        r = policy.rewards(rows)
        self.assertAlmostEqual(r["s3"], 0, places=2)
        self.assertAlmostEqual(r["big"], math.log(2010 / 1010), places=2)  # x2 = +0,69

    def test_learns_what_works(self):
        """Chaîne simulée où la narration double les vues : la politique doit l'apprendre et la recommander."""
        import random as rnd
        from shorts import policy
        rng = rnd.Random(3)
        obs = []
        for i in range(30):
            f = {d: rng.choice(policy.ARMS[d]) for d in policy.ARMS}
            obs.append((f, (0.7 if f["narration"] == "oui" else 0.0) + rng.gauss(0, 0.5)))
        bel = policy.beliefs(obs)
        pb = policy.prob_best(bel["narration"])
        self.assertGreater(pb["oui"], 0.9)
        self.assertEqual(policy.decision(bel["narration"]["oui"]["n"], pb["oui"]), "exploiter")
        rec = policy.recipes(bel, 50, rnd.Random(1))
        thompson = [r for r in rec if r["type"] == "thompson"]
        self.assertEqual(len(rec) - len(thompson), round(50 * policy.JOKER_SHARE))  # jokers au hasard pur
        self.assertGreater(sum(r["narration"] == "oui" for r in thompson), 0.9 * len(thompson))
        self.assertEqual(sum(r["type"] == "joker" for r in policy.recipes(bel, 7, rnd.Random(4))), 1)
        self.assertTrue(all(sum(r["series"] == s for r in rec[:7]) <= 3 for s in policy.ARMS["series"]))
        # sans données : tout est à explorer, et les recettes varient
        bel0 = policy.beliefs([])
        self.assertEqual(policy.decision(0, 0.5), "explorer")
        self.assertGreater(len({r["series"] for r in policy.recipes(bel0, 14, rnd.Random(2))}), 3)
        text, data = policy.report(obs, 7, seed=1)
        self.assertIn("Recettes", text)
        self.assertEqual(len(data["recipes"]), 7)

    def test_features_from_brief(self):
        from shorts import brief, policy
        b = brief.normalize({"id": "x", "source": "x.mp4", "series": "souvenir", "hook_type": "date+lieu",
                             "segments": [{"start": 0, "end": 12}], "hook": {"text": "Tilted, 2018."},
                             "end_question": "Where did you land?", "narration": [{"text": "a b", "start": 1, "end": 2}]})
        f = policy.features(b, {"published": "2027-01-04", "hour": "19"})
        self.assertEqual((f["series"], f["hook"], f["format"], f["durée"], f["narration"], f["fin"], f["jour"],
                          f["créneau"]), ("souvenir", "date+lieu", "clip", "<15 s", "oui", "question", "lun", "soir"))


if __name__ == "__main__":
    unittest.main()


class TestPlanifier(unittest.TestCase):
    def test_ready_and_plan(self):
        import planifier
        from datetime import date
        with mock.patch.object(planifier, "note", side_effect=lambda s, n=None: {"a": 9, "b": 6.5, "c": 7, "d": 9}.get(s)):
            ok, refused = planifier.ready(["a", "b", "c", "d", "e"], {}, {"d"}, rendered=lambda s: s != "e")
        self.assertEqual(ok, ["a", "c"])
        self.assertEqual(len(refused), 3)
        p = planifier.plan(ok, date(2026, 12, 16), hour="18:30")
        self.assertEqual([(s, w.day, w.hour) for s, w in p], [("a", 16, 18), ("c", 18, 18)])  # stock < 3 : un jour sur 2
        p = planifier.plan(["a", "b", "c", "d"], date(2026, 12, 16), days=3)
        self.assertEqual(len(p), 3)

    def test_barre(self):
        import planifier
        self.assertEqual(planifier.barre(set(map(str, range(20)))), 7)
        self.assertEqual(planifier.barre(set(map(str, range(21)))), 8)

    def test_slot(self):
        import planifier
        from datetime import date
        self.assertEqual(planifier.slot_for(date(2026, 12, 16), {"decisions": {"créneau": {"nuit": "exploiter"}}}),
                         ("nuit", "01:00"))
        self.assertIn(planifier.slot_for(date(2026, 12, 16), {}), planifier.SLOTS)

    def test_note_lowest(self):
        import planifier
        with mock.patch.object(planifier, "_json", return_value={"score": 10}):
            self.assertEqual(planifier.note("x", {"x": 7}), 7)


class TestViewer(unittest.TestCase):
    def test_viewer_warnings(self):
        b = {"texts": [{"text": "The robot all of Fortnite hated.", "start": 0, "end": 3, "style": "hook"}],
             "narration": [{"text": "Season X, 2019.", "start": 1.6, "end": 3.0},
                           {"text": "Wait...", "start": 5, "end": 6},
                           {"text": "Added in August 2019.", "start": 7, "end": 8}],
             "badge": {"text": "Fortnite · Season X · 2019"}}
        w = brief.viewer_warnings(b)
        self.assertEqual(sum("en même temps" in x for x in w), 1)
        self.assertEqual(sum("passe-partout" in x for x in w), 1)
        self.assertEqual(sum("répète le badge" in x for x in w), 1)


class TestMemoire(unittest.TestCase):
    def test_build(self):
        from shorts import memoire
        reps = [{"date": "2026-12-07", "items": [
                    {"id": "a", "title": "Old Fortnite memories", "views": 1000, "outlier": 5, "duration": 30,
                     "sound": "House of Memories Funk - Slowed"},
                    {"id": "b", "title": "random clip", "views": 50, "outlier": 1, "duration": 50}]},
                {"date": "2026-12-14", "items": [
                    {"id": "a", "title": "Old Fortnite memories", "views": 8000, "outlier": 6, "duration": 30,
                     "sound": "HOUSE OF MEMORIES FUNK - Edit"}]}]
        mem = memoire.build(reps)
        a = next(m for m in mem["items"] if m["id"] == "a")
        self.assertEqual(a["times_seen"], 2)
        self.assertEqual(a["speed"], 1000)
        self.assertEqual(mem["sounds"][0]["weeks"], 2)  # variantes regroupées
        self.assertIn("house of memories funk", memoire.markdown(mem))


class TestNiche(unittest.TestCase):
    def test_pick_favors_nostalgia(self):
        import scroll
        mk = lambda i, t, v: {"id": i, "title": t, "age_days": 5, "views": v, "views_per_day": v / 5, "duration": 30}
        items = [mk("a", "Custom skin batch", 900_000), mk("b", "Trailer reveal", 800_000),
                 mk("c", "Old Fortnite memories", 50_000), mk("d", "OG Season X vs new", 40_000)]
        hot = [d["id"] for d in scroll.pick(items, days=21, k=3)]
        self.assertIn("c", hot)
        self.assertIn("d", hot)


class TestSons(unittest.TestCase):
    def test_library_and_recommend(self):
        from shorts import sons
        reps = [{"date": "2026-12-07", "items": [{"id": "a", "url": "u/a", "title": "Old Fortnite", "views": 1000,
                                                  "sound": "HOUSE OF MEMORIES FUNK - Slowed"}]},
                {"date": "2026-12-14", "items": [{"id": "b", "url": "u/b", "title": "OG memories", "views": 5000,
                                                  "sound": "House of Memories Funk - Edit"},
                                                 {"id": "c", "url": "u/c", "title": "x", "views": 10,
                                                  "sound": "https://youtu.be/zzz"}]}]
        manual = [{"name": "House of Memories (Panic! At The Disco)", "moods": ["nostalgie"],
                   "aliases": ["house of memories funk"]}]
        lib = sons.build(reps, [], manual, {}, [])
        hom = lib["sounds"][0]
        self.assertEqual(hom["name"], "House of Memories (Panic! At The Disco)")
        self.assertEqual(hom["n_shorts"], 2)
        self.assertEqual(hom["trend"], "monte")
        self.assertEqual(hom["status"], "protégé")
        self.assertEqual(lib["unresolved"], ["https://youtu.be/zzz"])
        self.assertEqual(sons.recommend("nostalgie", lib)["name"], hom["name"])

    def test_personal_sound(self):
        from shorts import musique
        d = TMP / "musique_perso"
        (d / "perso").mkdir(parents=True, exist_ok=True)
        (d / "perso" / "house_of_memories.mp3").write_bytes(b"x")
        st = TMP / "reglages.json"
        b = {"music": {"mood": "nostalgie"}, "segments": [{"start": 0, "end": 5}]}
        with mock.patch.object(musique, "SETTINGS", st):
            st.write_text('{"sons_perso_dans_fichier": false}')
            self.assertIsNone(musique.personal(b, d))
            st.write_text('{"sons_perso_dans_fichier": true}')
            with mock.patch("shorts.sons._json", return_value={"sounds": [{"key": "house of memories", "moods": ["nostalgie"]}]}):
                self.assertEqual(musique.personal(b, d)["file"], "perso/house_of_memories.mp3")


class TestVariete(unittest.TestCase):
    def _b(self, short, look="vhs", start=0.0):
        return {"short": short, "id": "v", "look": look, "layout": "blur", "texts": [], "_total": 10,
                "segments": [{"id": "v", "start": start, "end": start + 5}]}

    def test_monotonie(self):
        from shorts import variete
        bs = [self._b(str(i)) for i in range(5)]
        self.assertIn(("look", "vhs", 5, 5), variete.monotonie(bs))
        self.assertEqual(variete.monotonie(bs[:4]), [])  # trop peu pour juger
        looks = [self._b(str(i), look) for i, look in enumerate(["vhs", "vhs", "vhs", "clean", "clean"])]
        self.assertNotIn("look", [m[0] for m in variete.monotonie(looks)])

    def test_images_communes(self):
        from shorts import variete
        bs = [self._b("a", start=0), self._b("b", start=3), self._b("c", start=50)]
        self.assertEqual(variete.images_communes(bs), [("a", "b", 2.0)])


class TestRetention(unittest.TestCase):
    B = {"_total": 10.0, "segments": [{"start": 0, "end": 6, "speed": 1, "hold": 0}, {"start": 20, "end": 24, "speed": 1, "hold": 0}],
         "texts": [{"text": "Hook", "start": 0, "end": 3}], "narration": [{"text": "Boring part", "start": 6, "end": 8}]}

    def test_chute_reliee_a_l_ecran(self):
        import retention
        c = [(i / 10, 100.0 if i < 62 else 60.0) for i in range(101)]
        r = retention.analyser(c, self.B)
        self.assertEqual(len(r["chutes"]), 1)
        self.assertIn("Boring part", r["fuite"])
        self.assertIn("plan 2/2", r["fuite"])

    def test_accroche(self):
        import retention
        c = [(i / 10, max(50.0, 100 - 2.5 * i)) for i in range(101)]
        r = retention.analyser(c, self.B)
        self.assertEqual(r["reste_a_3s"], 50)
        self.assertIn("accroche", r["fuite"])
        self.assertIn("pas de fuite", retention.analyser([(i / 10, 100 - i / 10) for i in range(101)], self.B)["fuite"])

    def test_csv(self):
        import retention
        p = TMP / "r.csv"
        attendu = [(i, 100 - i) for i in range(11)]
        for nom, lignes in {"%": [f"{i * 10},{100 - i}%" for i in range(11)],
                            "mm:ss": [f"0:{i:02d},{100 - i}" for i in range(11)],
                            "0-1, français": [f"{i / 10:.1f};{(100 - i) / 100:.2f}".replace(".", ",") for i in range(11)]}.items():
            p.write_text("position,retention\n".replace(",", ";" if "français" in nom else ",") + "\n".join(lignes), "utf-8")
            for (x, y), (ax, ay) in zip(retention.lire_csv(p, 10.0), attendu, strict=True):
                self.assertAlmostEqual(x, ax, msg=nom)
                self.assertAlmostEqual(y, ay, msg=nom)

    def test_api(self):
        import retention
        api = mock.MagicMock()
        api.reports().query().execute.side_effect = [{"rows": [[1500, 82.34]]},
                                                     {"rows": [[i / 100, 1.2] for i in range(1, 101)]}]
        c, extra = retention.relever(api, "x" * 11, "2026-12-20", 10.0)
        self.assertEqual((len(c), extra), (100, {"vues": 1500, "avg_view_pct": 82.3}))
        self.assertAlmostEqual(c[-1][1], 120)
        self.assertEqual(retention.video_id("https://youtube.com/shorts/abcdefghijk?x=1"), "abcdefghijk")
