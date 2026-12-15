#!/usr/bin/env python3
"""T066: 台帳に載っていなかった T052〜T066 を、指示アプリの正規API（localhost:8765）経由で登録する。
台帳の手編集はしない。IDはサーバーが連番で振るので、最大IDが T051 のときだけ実行する。
使い方: python -I work\\claude\\t066\\register_t052_t066.py [--dry-run]
"""
import json
import sys
import urllib.request

API = "http://127.0.0.1:8765"
SRC = "（T066で後追い登録。元の依頼文: work/prompt-claude-{n}.txt / 実行ログ: runs/{N}-dev.log）"

# (title, 成果物の場所と結果, progress)
TASKS = [
    ("今年のAIの進化の振り返りと活用され方（ブログ記事）",
     "ジェーン調査 work/t052-jane.md → クララ執筆 work/t052-article.txt（報告 work/t052-claude.md）。実行ログ exit=0", 100),
    ("2026年AIまとめ ライト版（5分で読める版）",
     "work/t053-article.txt（報告 work/t053-claude.md）。実行ログ exit=0", 100),
    ("ねきロボの3Dアバター化（第1段階・計画）",
     "review/t054-nekirrobo-3d-plan.md、作業 work/t054-nekirrobo-3d/。実行ログ exit=0", 100),
    ("Blender持ち運び版の導入と、ねきロボ3D制作の開始",
     "scripts/setup-blender.ps1、work/t054-nekirrobo-3d/。実行ログ exit=0", 100),
    ("ねきロボ頭部の生成と確認画像",
     "work/t054-nekirrobo-3d/renders/。体の制作と線の描き方は森田さんへ質問済み。実行ログ exit=0", 100),
    ("ねきロボ頭部の顔修正",
     "work/t054-nekirrobo-3d/renders/。実行ログ exit=0", 100),
    ("ブログ下書き（12/15分）：AIで自動ブログを回す現実",
     "work/t058-article.txt、アイキャッチ work/t058-eyecatch.png（報告 work/t058-claude.md）。WordPress保存はふわ担当。実行ログ exit=0", 100),
    ("ねきロボ3D 表情切り替え＋体制作",
     "work/t054-nekirrobo-3d/（build_avatar.py ほか）。実行ログ exit=0", 100),
    ("ねきロボ3D 造形を細かくする",
     "review/t054-v2-detail.md、work/t054-nekirrobo-3d/renders/avatar_v2/。実行ログ exit=0", 100),
    ("ねきロボ3D 骨入れ・VRM化・Quest軽量版",
     "review/t054-rig-vrm.md、work/t054-nekirrobo-3d/rig/（VRM・FBXはGit対象外）。実行ログ exit=0", 100),
    ("ねきロボ3D Quest版Good化＋作者名設定",
     "review/t054-quest-good.md。実行ログ exit=0", 100),
    ("ねきロボVRChatアップロード準備（予備PCで試す）",
     "review/t062-vrchat-spare-pc.md、work/vrchat-upload-guide.md。環境確認のみ完了。Unity/VCCの導入が許可設定で止まりT064へ。Unityアカウントのログインは森田さん本人の作業", 30),
    ("Unity/VCC導入",
     "Unity HubとVCCは導入済み。Unity本体 2022.3.22f1 はインストール50%で止まり時間切れ（管理者権限が必要）。ログ runs/T064-unity-install.log。森田さんの操作待ち", 60),
    ("muse Office拡張 Phase 1 環境調査",
     "review/t065-muse-office-phase1-env.md、work/claude/muse-office/progress.md。実行ログ exit=0", 100),
    ("Gitバックアップ（GitHub非公開リポジトリ）",
     "作業中（クララ）：.gitignore整備・台帳補充・コミット・push。結果は work/claude/muse-office/progress.md", 50),
]


def call(method, path, payload=None):
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    dry = "--dry-run" in sys.argv
    ids = [t["id"] for t in call("GET", "/api/state")["tasks"]]
    if max(int(i[1:]) for i in ids) != 51:
        print("最大IDが T051 ではないので中止:", ids[-3:])
        return 1
    for i, (title, result, progress) in enumerate(TASKS):
        n = 52 + i
        tid = f"T{n:03d}"
        body = SRC.format(n=f"t{n:03d}", N=tid)
        if dry:
            print(tid, title, progress)
            continue
        task = call("POST", "/api/instructions", {"title": title, "body": body, "priority": "medium", "targets": ["claude"]})["task"]
        assert task["id"] == tid, (task["id"], tid)
        call("POST", f"/api/tasks/{tid}/assign", {"owner": "claude", "verifier": "", "subtasks": []})
        call("POST", f"/api/tasks/{tid}/report", {"agent": "claude", "progress": progress, "content": result})
        print("登録", tid, title, f"{progress}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
