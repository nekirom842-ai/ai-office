"""T025 video_pipeline のテスト。実行: python -I scripts\\test_video_pipeline.py
faster-whisper はスタブに差し替える（未導入でも動く）。ffmpeg があれば T021 の30秒サンプルで実書き出しも確認する。
一時フォルダのみ使用し、ワークスペースの inbox-video / work\\video には触れない。
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_pipeline as vp  # noqa: E402

SAMPLE = os.path.join(vp.ROOT, "work", "claude", "t021-bench", "sample-1080p.mp4")


class Pure(unittest.TestCase):
    def test_parse_time(self):
        self.assertEqual(vp.parse_time(62.5), 62.5)
        self.assertEqual(vp.parse_time("62.5"), 62.5)
        self.assertEqual(vp.parse_time("01:02.5"), 62.5)
        self.assertEqual(vp.parse_time("1:00:01"), 3601.0)
        for bad in ("1:75", "abc", -1, None, True, "1::2"):
            with self.assertRaises(vp.PlanError):
                vp.parse_time(bad)

    def test_ranges(self):
        self.assertEqual(vp.merge_ranges([(5, 8), (1, 2), (7, 10)]), [(1, 2), (5, 10)])
        self.assertEqual(vp.complement([(0, 2), (5, 10)], 12), [(2, 5), (10, 12)])
        self.assertEqual(vp.complement([(1, 2)], 2.1), [(0, 1)])  # 0.3秒未満の端切れは捨てる

    def test_remap(self):
        segs = [{"start": 0, "end": 4, "text": "a"}, {"start": 6, "end": 9, "text": "b"}]
        out = vp.remap_segments(segs, [(0, 3), (7, 10)])
        self.assertEqual([(s["start"], s["end"], s["text"]) for s in out], [(0, 3, "a"), (3, 5, "b")])

    def test_ps_quote_and_safe_name(self):
        self.assertEqual(vp.ps_quote("it's"), "'it''s'")
        self.assertEqual(vp.safe_name('a/b:c* d'), "a_b_c__d")

    def test_cut_command_shape(self):
        cmd = vp.cut_command("in.mp4", "out.mp4", [(0, 1), (2, 3)], True, "x264")
        fc = cmd[cmd.index("-filter_complex") + 1]
        self.assertIn("concat=n=2:v=1:a=1[outv][outa]", fc)
        self.assertIn("-n", cmd)  # 上書きしない
        cmd = vp.cut_command("in.mp4", "out.mp4", [(0, 1)], False, "qsv")
        self.assertNotIn("[outa]", cmd)
        self.assertIn("h264_qsv", cmd)

    def test_crop_x(self):  # T033 ID34
        base = {"id": "c", "start": 0, "end": 5, "vertical": True}
        center = vp.clip_command("in.mp4", "o.mp4", dict(base), True, "x264")
        self.assertIn("crop=trunc(ih*9/16/2)*2:ih,scale=1080:1920,setsar=1", center)  # 既定は従来どおり中央
        left = vp.clip_command("in.mp4", "o.mp4", dict(base, crop_x=0.0), True, "x264")
        self.assertIn("crop=trunc(ih*9/16/2)*2:ih:trunc((iw-ow)*0.000/2)*2:0,scale=1080:1920,setsar=1", left)

    def test_split_segments(self):  # T033 ID33
        segs = [{"start": i * 10, "end": i * 10 + 9, "text": "あ" * 80} for i in range(10)]
        parts = vp.split_segments(segs, 300)
        self.assertGreater(len(parts), 1)
        self.assertEqual(sum(len(p) for p in parts), 10)  # 区間を落とさない
        self.assertEqual(len(vp.split_segments(segs, 100000)), 1)
        self.assertEqual(vp.split_segments([], 100), [[]])


class WithTemp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="t025-")
        self.saved = (vp.ROOT, vp.INBOX, vp.JOBS)
        vp.INBOX = os.path.join(self.tmp, "inbox-video")
        vp.JOBS = os.path.join(self.tmp, "work", "video")
        os.makedirs(vp.INBOX)
        self.saved_tr = vp.transcribe
        vp.transcribe = lambda *a, **k: {"duration": 30.0, "language": "ja", "segments": [
            {"start": 0.5, "end": 4.0, "text": "こんにちは"}, {"start": 10.0, "end": 14.0, "text": "本題です"}]}

    def tearDown(self):
        vp.ROOT, vp.INBOX, vp.JOBS = self.saved
        vp.transcribe = self.saved_tr
        shutil.rmtree(self.tmp, ignore_errors=True)  # テスト用一時フォルダのみ

    def args(self, *extra):
        return ["scan", "--min-age", "0"] + list(extra)

    def put(self, name, src=None):
        p = os.path.join(vp.INBOX, name)
        if src:
            shutil.copy2(src, p)
        else:
            with open(p, "wb") as f:
                f.write(b"x" * 10)
        return p

    def test_scan_new_once_and_ignore_partial(self):
        self.put("動画 1.mp4")
        self.put("dl.mp4.crdownload")
        self.assertEqual(vp.main(self.args()), 0)
        job = os.path.join(vp.JOBS, "動画_1")
        st = json.load(open(os.path.join(job, "state.json"), encoding="utf-8"))
        self.assertEqual(st["status"], "transcribed")
        req = open(os.path.join(job, "jane-request.md"), encoding="utf-8").read()
        self.assertIn("[00:10-00:14] 本題です", req)
        self.assertNotIn("{{", req)
        self.assertTrue(os.path.isfile(os.path.join(job, "transcript.srt")))
        self.assertEqual(len(os.listdir(vp.JOBS)), 2)  # 動画_1 と pipeline.log（crdownloadは無視）
        mtime = os.path.getmtime(os.path.join(job, "transcript.json"))
        vp.main(self.args())  # 2回目は再処理しない
        self.assertEqual(mtime, os.path.getmtime(os.path.join(job, "transcript.json")))

    def test_recent_file_skipped(self):
        self.put("new.mp4")
        vp.main(["scan", "--min-age", "3600"])
        self.assertFalse(os.path.isdir(os.path.join(vp.JOBS, "new")))

    def test_plan_errors(self):
        self.put("v.mp4")
        vp.main(self.args())
        plan = os.path.join(vp.JOBS, "v", "plan.json")
        for bad in ({"cuts": [{"start": "00:05", "end": "00:02"}]},
                    {"clips": [{"start": 0, "end": 99}]},
                    {"clips": [{"id": "a", "start": 0, "end": 1}, {"id": "a", "start": 2, "end": 3}]},
                    {"clips": [{"start": 0, "end": 1, "vertical": True, "crop_x": 1.5}]}):
            json.dump(bad, open(plan, "w", encoding="utf-8"))
            self.assertEqual(vp.main(["check", plan]), 1, bad)

    def test_long_split_and_merge(self):  # T033 ID33
        vp.transcribe = lambda *a, **k: {"duration": 3000.0, "language": "ja", "segments": [
            {"start": i * 10.0, "end": i * 10.0 + 9, "text": "長い話" * 100} for i in range(100)]}
        self.put("long.mp4")
        self.assertEqual(vp.main(self.args()), 0)
        job = os.path.join(vp.JOBS, "long")
        parts = sorted(n for n in os.listdir(job) if n.startswith("jane-request-part"))
        self.assertGreater(len(parts), 1)
        for n in parts:
            body = open(os.path.join(job, n), encoding="utf-8").read()
            self.assertLess(len(body), vp.JANE_MAX_CHARS + 3000)
            self.assertNotIn("{{", body)
        self.assertIn(parts[0], open(os.path.join(job, "jane-request.md"), encoding="utf-8").read())  # 目次
        for i in (1, 2):
            json.dump({"cuts": [{"start": i * 100, "end": i * 100 + 5}],
                       "clips": [{"id": "c1", "start": i * 100, "end": i * 100 + 30}], "notes": "n%d" % i},
                      open(os.path.join(job, "plan-part%d.json" % i), "w", encoding="utf-8"))
        self.assertEqual(vp.main(["merge", job]), 0)
        merged = json.load(open(os.path.join(job, "plan.json"), encoding="utf-8"))
        self.assertEqual([c["id"] for c in merged["clips"]], ["p1-c1", "p2-c1"])  # id重複を避ける
        self.assertEqual(len(merged["cuts"]), 2)
        self.assertEqual(vp.main(["merge", job]), 1)  # 既存 plan.json は上書きしない

    @unittest.skipUnless(os.path.isfile(SAMPLE) and vp.find_tool("ffmpeg"), "ffmpeg またはサンプル動画なし")
    def test_build_real_ffmpeg(self):
        self.put("sample.mp4", SAMPLE)
        vp.main(self.args())
        plan = os.path.join(vp.JOBS, "sample", "plan.json")
        with open(plan, "w", encoding="utf-8") as f:  # ジェーンの返答をコードブロックごと貼った想定
            f.write('はい、以下です。\n```json\n' + json.dumps({
                "cuts": [{"start": "00:05", "end": "00:10"}, {"start": 20, "end": 25},
                         {"start": 1, "end": 2, "adopt": False}],
                "clips": [{"id": "c1", "start": "00:12", "end": "00:18", "vertical": True}]}) + '\n```\n')
        self.assertEqual(vp.main(["check", plan]), 0)
        self.assertEqual(vp.main(["build", plan, "--run"]), 0)
        out = os.path.join(vp.JOBS, "sample", "out")
        fp = vp.find_tool("ffprobe")
        def probe(p):
            r = subprocess.run([fp, "-v", "error", "-show_entries", "format=duration:stream=width,height",
                                "-of", "json", p], capture_output=True, text=True)
            return json.loads(r.stdout)
        d = probe(os.path.join(out, "edited.mp4"))
        self.assertAlmostEqual(float(d["format"]["duration"]), 20.0, delta=0.2)  # 30 - 5 - 5
        c = probe(os.path.join(out, "clip-c1.mp4"))
        self.assertAlmostEqual(float(c["format"]["duration"]), 6.0, delta=0.2)
        self.assertIn({"width": 1080, "height": 1920}, [s for s in c["streams"] if "width" in s])
        srt = open(os.path.join(out, "edited.srt"), encoding="utf-8").read()
        self.assertIn("00:00:05,000 --> 00:00:09,000\n本題です", srt)  # 10-14秒 → 5秒前へ
        self.assertTrue(os.path.isfile(os.path.join(vp.JOBS, "sample", "edit.ps1")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
