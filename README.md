# wa-japan-rework-text

World-Ablaze/world-ablaze-beta の Japan-Rework ブランチから、文字のファイルだけを写したもの。Gemini のウェブ版にリポジトリとして取り込むために使う（取り込みの上限は5,000個・100MB）。

- 写しは **text ブランチ** にある。Gemini に渡す URL は `https://github.com/HAL2921/wa-japan-rework-text/tree/text`
- 毎時、Japan-Rework が変わっていたら GitHub Actions が写し直す（`.github/workflows/sync.yml`）。今すぐ写すときは Actions の画面で「Sync Japan-Rework text」→「Run workflow」。
- 写さないもの: 画像・音声・3Dモデルなどの文字以外のファイル、`map/`、`interface/equipmentdesigner/`。
- text ブランチは毎回1コミットで上書きする（履歴は残さない）。どの時点の写しかは text ブランチの `SOURCE.txt` に書いてある。
- 上限を超えそうになると Actions が失敗して止まる。そのときも text ブランチは前の写しのまま残る。
