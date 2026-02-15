# CDDBMETHODフォールバック対応 並行開発手順書

## 1. 目的
- 対象仕様: `docs/spec-cddbmethod-fallback.md`
- 目的: 親の `feature/*` ブランチを起点に、`add_feature` と `test_feature` の2ワークツリーで機能実装とテスト追加を並行実施する
- 方針:
  - ドキュメント変更は機能変更の一部として同じ機能系統で管理する
  - `main` では直接作業しない

## 2. ブランチ/ワークツリー構成
- リポジトリルート: `/Users/kichinosukey-mba/automatic-ripping-machine`
- 親ブランチ: `feature/cddbmethod-fallback`
- 子ブランチ:
  - `feature/cddbmethod-fallback-add` (worktree: `.trees/add_feature`)
  - `feature/cddbmethod-fallback-test` (worktree: `.trees/test_feature`)

構成イメージ:

```text
main
└─ feature/cddbmethod-fallback   (docsコミットを先行)
   ├─ feature/cddbmethod-fallback-add   -> .trees/add_feature
   └─ feature/cddbmethod-fallback-test  -> .trees/test_feature
```

## 3. 全体フロー
1. `main` を最新化して親ブランチ `feature/cddbmethod-fallback` を作成
2. 親ブランチで docs 2ファイルを先行コミット
3. 親ブランチ起点で `add`/`test` の2子ブランチworktreeを作成
4. `.trees/add_feature` と `.trees/test_feature` で並行開発
5. 子ブランチを親ブランチへ統合し、親ブランチから `main` へPR

## 4. 実施手順

### 4.1 親ブランチ作成と docs 先行コミット
リポジトリルートで実行:

```bash
git fetch --all --prune
git switch main
git pull --ff-only origin main

git switch -c feature/cddbmethod-fallback

git add docs/spec-cddbmethod-fallback.md docs/procedure-cddbmethod-parallel-worktree.md
git commit -m "docs: add fallback spec and parallel worktree procedure"
git push -u origin feature/cddbmethod-fallback
```

### 4.2 子ブランチworktree作成
親ブランチの先行docsコミットを基点に、2つのworktreeを作成:

```bash
git worktree add .trees/add_feature -b feature/cddbmethod-fallback-add feature/cddbmethod-fallback
git worktree add .trees/test_feature -b feature/cddbmethod-fallback-test feature/cddbmethod-fallback

git -C .trees/add_feature status --short --branch
git -C .trees/test_feature status --short --branch
```

### 4.3 機能実装（`.trees/add_feature`）
作業内容:
1. `setup/.abcde.conf` を更新
   - `CDDBMETHOD=musicbrainz` -> `CDDBMETHOD=musicbrainz,cddb`
2. ドキュメント追従
   - `arm_wiki/Config-abcde.conf.md`
   - 必要に応じて `README.md`, `arm_wiki/Home.md`, `CHANGELOG.md`
3. 運用注記
   - 既存 `/etc/arm/config/abcde.conf` は自動上書きしない前提を明記

確認コマンド:

```bash
cd .trees/add_feature
rg -n "CDDBMETHOD" setup/.abcde.conf
rg -n "musicbrainz|cddb" arm_wiki README.md
```

コミット例:

```bash
git -C .trees/add_feature add setup/.abcde.conf
git -C .trees/add_feature commit -m "feat: set CDDBMETHOD default to musicbrainz,cddb"

git -C .trees/add_feature add arm_wiki/Config-abcde.conf.md README.md arm_wiki/Home.md CHANGELOG.md
git -C .trees/add_feature commit -m "docs: update metadata provider description for fallback"
git -C .trees/add_feature push -u origin feature/cddbmethod-fallback-add
```

### 4.4 テスト追加（`.trees/test_feature`）
作業内容:
1. テストファイル追加（推奨）
   - `test/unittest/test_setup_abcde_conf.py`
2. テスト観点
   - `setup/.abcde.conf` に `CDDBMETHOD=musicbrainz,cddb` が存在
   - `CDDBMETHOD=musicbrainz` 単独値が残っていない
3. 必要に応じて静的確認
   - `scripts/docker/runit/arm_user_files_setup.sh`
   - `scripts/installers/DebianInstaller.sh`
   - コピー元が `setup/.abcde.conf` のままであること

ローカル実行:

```bash
cd .trees/test_feature
python -m pytest test/unittest -q
```

コミット例:

```bash
git -C .trees/test_feature add test/unittest/test_setup_abcde_conf.py
git -C .trees/test_feature commit -m "test: add regression test for CDDBMETHOD fallback default"
git -C .trees/test_feature push -u origin feature/cddbmethod-fallback-test
```

### 4.5 親ブランチへの統合
1. 先に機能側を親へ取り込む:

```bash
git switch feature/cddbmethod-fallback
git merge --no-ff feature/cddbmethod-fallback-add
```

2. テスト側を親へ追従させる:

```bash
git -C .trees/test_feature rebase feature/cddbmethod-fallback
python -m pytest test/unittest -q
```

3. テスト側を親へ取り込む:

```bash
git switch feature/cddbmethod-fallback
git merge --no-ff feature/cddbmethod-fallback-test
git push origin feature/cddbmethod-fallback
```

4. PR作成:
- head: `feature/cddbmethod-fallback`
- base: `main`
- 内容: docs先行コミット + 機能実装 + テスト追加

## 5. チェックリスト
- [ ] 親ブランチで docs 2ファイルの先行コミットが存在
- [ ] `setup/.abcde.conf` が `CDDBMETHOD=musicbrainz,cddb`
- [ ] 仕様と矛盾するドキュメント記述がない
- [ ] `test/unittest` に回帰テストを追加済み
- [ ] `python -m pytest test/unittest -q` が通過
- [ ] 親ブランチ `feature/cddbmethod-fallback` から `main` へPR済み

## 6. 補足（運用ルール）
- `main` は同期専用とし、直接コミットしない
- `add_feature` と `test_feature` で同一ファイルを同時編集しない
- `.trees/` 配下はコミット対象に含めない
- PR説明には「非対象: Pythonロジック変更なし」を明記する
