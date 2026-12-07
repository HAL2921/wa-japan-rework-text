# wa-japan-rework-text

World-Ablaze/world-ablaze-beta の Japan-Rework ブランチから、文字のファイルだけを写したもの。Gemini に読ませるために使う。

- **text ブランチ**: 文字のファイルをそのままの形で置いたもの。Gemini のリポジトリ取り込み（上限5,000個・100MB）用。URL は `https://github.com/HAL2921/wa-japan-rework-text/tree/text`
- **notebook ブランチ**: 同じファイルをパス順につなげて、30個弱にまとめたもの。Gemini のノートブック（旧 NotebookLM）のソース用（1個50万語まで、無料の枠で1冊50個まで）。各ファイルの頭に `===== FILE: パス =====` が入っていて、`00_index.txt` にどのソースにどのファイルが入っているかが書いてある。ブランチの画面の「Code」→「Download ZIP」でまとめて落とせる。URL は `https://github.com/HAL2921/wa-japan-rework-text/tree/notebook`
- 毎時、Japan-Rework が変わっていたら GitHub Actions が両方を写し直す（`.github/workflows/sync.yml`、まとめは `tools/make_notebook.py`）。今すぐ写すときは Actions の画面で「Sync Japan-Rework text」→「Run workflow」。
- 写さないもの: 画像・音声・3Dモデルなどの文字以外のファイル、`map/`、`interface/equipmentdesigner/`。
- 両ブランチとも毎回1コミットで上書きする（履歴は残さない）。どの時点の写しかは、text ブランチの `SOURCE.txt` と、notebook ブランチの各ファイルの頭に書いてある。
- 上限を超えそうになると Actions が失敗して止まる。そのときも両ブランチは前の写しのまま残る。
