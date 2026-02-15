# CDDBMETHODフォールバック対応 並行開発手順書

## 1. 目的
- 対象仕様: `docs/spec-cddbmethod-fallback.md`
- 目的: `add_feature` と `test_feature` の2ワークツリーで、機能実装とテスト追加を並行して進める
- 採用方針:
  - 統合順は `add_feature` を先に `main` へマージ
  - PRは機能PRとテストPRの2本に分離

## 2. 前提
- リポジトリルート: `/Users/kichinosukey-mba/automatic-ripping-machine`
- ワークツリー:
  - `.trees/add_feature` (branch: `add_feature`)
  - `.trees/test_feature` (branch: `test_feature`)
- 変更対象の中心:
  - `setup/.abcde.conf`
  - `arm_wiki/Config-abcde.conf.md`
  - 必要に応じて `README.md`, `arm_wiki/Home.md`, `CHANGELOG.md`

## 3. 全体フロー
1. 2ワークツリーを `origin/main` に同期
2. `add_feature` で仕様変更を実装しPR-1作成
3. `test_feature` でテスト追加を進める（並行）
4. PR-1マージ後に `test_feature` を `origin/main` に追従
5. テストを確定してPR-2作成
6. 両PRマージ後に最終確認

## 4. 実施手順

### 4.1 初期同期
リポジトリルートで実行:

```bash
git fetch --all --prune

git -C .trees/add_feature checkout add_feature
git -C .trees/test_feature checkout test_feature

git -C .trees/add_feature rebase origin/main
git -C .trees/test_feature rebase origin/main

git -C .trees/add_feature status --short --branch
git -C .trees/test_feature status --short --branch
```

### 4.2 機能実装（`add_feature`）
`.trees/add_feature` で実施:

1. `setup/.abcde.conf` を更新  
   - `CDDBMETHOD=musicbrainz` を `CDDBMETHOD=musicbrainz,cddb` に変更
2. ドキュメント更新  
   - `arm_wiki/Config-abcde.conf.md` の「musicbrainz単独」説明を更新
   - 必要に応じて `README.md`, `arm_wiki/Home.md` も整合
3. 既存環境への注意を明記  
   - 既存 `/etc/arm/config/abcde.conf` は自動上書きしない設計であること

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
```

PR-1:
- ブランチ: `add_feature`
- ベース: `main`
- 目的: 仕様の機能変更（設定値・ドキュメント）を先行統合

### 4.3 テスト追加（`test_feature`）
`.trees/test_feature` で並行実施:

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

### 4.4 統合順（固定）
1. PR-1（`add_feature -> main`）を先にマージ
2. `test_feature` を `main` へ追従

```bash
git -C .trees/test_feature fetch origin
git -C .trees/test_feature rebase origin/main
```

3. 必要な修正後、PR-2を作成

PR-2:
- ブランチ: `test_feature`
- ベース: `main`
- 目的: `CDDBMETHOD` デフォルト変更の回帰テストを追加

## 5. チェックリスト

### 5.1 PR-1（機能）
- [ ] `setup/.abcde.conf` が `musicbrainz,cddb`
- [ ] 仕様と矛盾するドキュメント記述がない
- [ ] 既存ユーザー設定非上書きの前提を説明済み

### 5.2 PR-2（テスト）
- [ ] 追加テストが `test/unittest` に存在
- [ ] `python -m pytest test/unittest -q` が通過
- [ ] `add_feature` マージ後の `main` 追従済み

### 5.3 最終
- [ ] `main` 上で `CDDBMETHOD=musicbrainz,cddb` を確認
- [ ] `CHANGELOG.md` に変更点を記載（必要時）

## 6. 補足（運用ルール）
- `add_feature` と `test_feature` で同一ファイルを同時編集しない（競合回避）
- PR説明には必ず「非対象: Pythonロジック変更なし」を記載
- 既存環境の `abcde.conf` は手動更新が必要であることを明記
