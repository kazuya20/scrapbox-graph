# scrapbox-graph

Scrapbox(Cosense)プロジェクトのページとリンクを、Obsidian のグラフビューのようなネットワーク図にするコマンドラインツールです。
サムネイル画像があるページは、ノードにその画像を表示します。



<!-- スクリーンショットをここに置く -->
<!-- ![グラフビューの例](docs/screenshot.png) -->

## できること

- プロジェクト内のすべてのページをノードとして描きます。
- ページ同士のリンクを矢印として描きます。
- まだページがないリンク(空リンク)は、灰色の点で描きます。
- リンクの多いページほど、ノードを大きく描きます。
- ノードをダブルクリックすると、Scrapbox のそのページを開きます。
- 結果は 1 つの HTML ファイルに保存されます。ブラウザで開くだけで見られます。

## インストール

Python 3.10 以上が必要です。

[uv](https://docs.astral.sh/uv/) を使う場合は、次のコマンドでインストールします。

```sh
uv tool install git+https://github.com/kazuya20/scrapbox-graph
```

[pipx](https://pipx.pypa.io/) を使う場合は、次のコマンドでインストールします。

```sh
pipx install git+https://github.com/kazuya20/scrapbox-graph
```

## 使い方

プロジェクト名を渡すと、グラフを描いた HTML ファイルができます。
プロジェクト名とは`https://scrapbox.io/<ここ>` の部分です。

```sh
scrapbox-graph help-jp --open
```

この例では`help-jp-graph.html` が作られ、ブラウザで開きます。

### 非公開プロジェクトの場合

非公開プロジェクトではログイン情報が必要です。
ブラウザで Scrapbox にログインしたときの Cookie `connect.sid` の値を、環境変数 `COSENSE_SID` に設定してください。

Connect.sidについてくわしくは[こちら](https://scrapbox.io/scrapboxlab/connect.sid)を参照してください。

macOS / Linux では次のように設定します。

```sh
export COSENSE_SID="s%3A..."
scrapbox-graph my-private-project --open
```

Windows(PowerShell)では次のように設定します。

```powershell
$env:COSENSE_SID = "s%3A..."
scrapbox-graph my-private-project --open
```

`connect.sid` の値はブラウザの開発者ツールを開き、Application → Cookies → `https://scrapbox.io` で確認できます。

### オプション

| オプション | 説明 |
|---|---|
| `-o`, `--output FILE` | 出力する HTML のファイル名を指定します。既定は `<プロジェクト名>-graph.html` です。 |
| `--sid SID` | `connect.sid` を直接指定します。シェルの履歴に残るため、通常は環境変数を使ってください。 |
| `--no-missing` | 空リンクを描きません。 |
| `--no-images` | サムネイル画像を使いません。 |
| `--min-degree N` | リンク数が N 未満のページを描きません。 |
| `--max-nodes N` | 描くページの上限です。リンクの多い順に N 個だけ残します。既定は 1500 で、0 にすると上限をなくします。 |
| `--cache-dir DIR` | 取得したデータを保存する場所を指定します。既定は `.cache` です。 |
| `--refresh` | 保存したデータを使わず、取得し直します。 |
| `--open` | HTML を作ったあと、ブラウザで開きます。 |

## 既知の制限

- ブラウザが HTML から直接画像を読み込むため、非公開プロジェクトにアップロードした画像(`scrapbox.io/files/...`)は、サムネイルとして表示されない場合があります。
- ページ数が千を超えると、ブラウザでの表示が重くなることがあります。`--min-degree` で描くページを減らしてください。


## ライセンス

[MIT License](LICENSE) 

| ライブラリ | ライセンス |
|---|---|
| [requests](https://github.com/psf/requests) | Apache License 2.0 |
| [pyvis](https://github.com/WestHealth/pyvis) | BSD 3-Clause License |
| [vis-network](https://github.com/visjs/vis-network) | Apache License 2.0 / MIT License |
