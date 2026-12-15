# T019 項目2「起動前の認証状態チェック」検証報告（調査部 / agent: gemini）

検証日時: 2026-12-13 02:17  
検証対象:
- `scripts\preflight-auth.ps1`
- `docs\office-workflow.md`（「起動前の認証チェック（T019-2）」）

※認証ファイルの中身・パスワード・APIキーは一切読んでいません。アカウント名も記載していません。

---

## 1. 実測結果

### (1) `scripts\preflight-auth.ps1 -Agent agy`
```text
Preflight auth check  2026-12-13 02:17:15
  [agy    ] auth: UNKNOWN  quota: 36%      (could not confirm (exit ))
RESULT: UNKNOWN - not verified. Do not treat as OK; report before launching.
EXIT=2
```

### (2) `scripts\preflight-auth.ps1 -Agent claude`
```text
Preflight auth check  2026-12-13 02:17:18
  [claude ] auth: UNKNOWN  quota: unknown  (could not confirm (exit ))
RESULT: UNKNOWN - not verified. Do not treat as OK; report before launching.
EXIT=2
```

### (3) `claude --help` での `auth` サブコマンド確認
`claude --help | Select-String -Pattern "auth"` の結果、`auth  Manage authentication` が存在することを確認しました。

---

## 2. 確認観点ごとの検証結果

1. **認証切れ時に起動せず報告できるか**: **条件付きOK（コード上は可能／認証切れ実機再現は未実施）**
   - `Get-AuthResult` 内で `NgPattern` に一致した場合は `$probe.Exit` を見ずに `EXPIRED`（終了コード `1`）を返し、起動しない仕様になっています。
2. **残量が取得できない場合に「不明」として扱われるか**: **OK**
   - `claude` は `QuotaPattern = $null` のため `quota: unknown` と表示されました。`agy` は数値取得時のみ `quota: 36%` と表示されました。
3. **ジェーンはタスクスケジューラ経由では認証が読めずSSH前景実行が必要という既知条件と矛盾しないか**: **矛盾しない**
   - タスクスケジューラ経由で認証が読めない場合は `EXPIRED`（終了コード `1`）または `UNKNOWN`（終了コード `2`）となり、いずれも正常扱いせず起動を止めて報告する設計と整合します。

---

## 3. 発見された不具合と具体的な修正案

### 不具合
`scripts\preflight-auth.ps1` の `Invoke-Probe`（52〜60行目）で `Start-Process -PassThru` と `$p.WaitForExit(...)` を使用しているため、PowerShell 5.1 の仕様により終了後に `$p.ExitCode` が `$null` になります。
- 実測出力でも `(exit )` と空欄になっており、`agy` は `quota: 36%` を取得できているにもかかわらず `($probe.Exit -eq 0)` が偽となり `UNKNOWN`（終了コード `2`）に誤判定されました。

### 修正案（開発部への差し戻し提案）
`Invoke-Probe` 内で `ExitCode` を確実に取得できるよう、以下のいずれかに修正してください。
- **案A（推奨）**: `Start-Process` ではなく `[System.Diagnostics.Process]` を直接生成し、`Start()` → `WaitForExit($TimeoutSec * 1000)` → `$p.ExitCode` を取得する（タイムアウト制御を維持しつつ確実に終了コードが取れます）。
- **案B**: `Start-Process -PassThru` を使う場合は、`Start-Process` 直後に `$null = $p.Handle` を参照してプロセスハンドルを保持させてから `WaitForExit` を呼ぶ。

---

## 目安箱
- [懸念点] `preflight-auth.ps1` は現状のままだと `$p.ExitCode` が `$null` になり常に `exit 2`（UNKNOWN）で起動不能になるため、開発部で修正・再テストした後に起動スクリプトへ組み込む必要があります。
- [効率化] 開発部がシェル実行不可で未テストのまま検証へ回す場合、検証で見つかった不具合の修正を開発部へ差し戻す手順を最初から想定しておくと手戻りが明確になります。
