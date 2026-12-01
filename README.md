# fresh-fui-theme

[Fresh](https://github.com/sinelaw/fresh) 用の FUI (Futuristic UI) 配色。暗い地 + 1 色の発光 + 細線、という
文法のテーマを、パレット定義 (`build.py` の `PALETTES`) から生成する。パレットと派生規則 (コード面の地の持ち上げ、
構文色の鎮静化) は [zed-fui-theme](https://github.com/kobago/zed-fui-theme) /
[vscode-fui-theme](https://github.com/kobago/vscode-fui-theme) と同じなので、エディタ間で見た目が揃う。
端末側は [ghostty-fui-theme](https://github.com/kobago/ghostty-fui-theme) と組み合わせる。

動作確認: Fresh 0.5.10 / CachyOS (2026-12)。依存は Python 3 標準ライブラリのみ。

| fui-cyan | fui-amber | fui-green |
|---|---|---|
| ![fui-cyan](screenshots/fui-cyan.png) | ![fui-amber](screenshots/fui-amber.png) | ![fui-green](screenshots/fui-green.png) |

## 使い方

```sh
./install.sh          # build.py → ~/.config/fresh/themes/packages/fui-theme/ へコピー (root 不要)
```

Fresh で `Ctrl+P` → **Select Theme** → `fui-cyan` / `fui-amber` / `fui-green` を選ぶ。
設定ファイルに書くなら `~/.config/fresh/config.json` に次のように書く。

```json
{ "theme": "fui-cyan" }
```

Fresh 側のパッケージマネージャーで入れることもできる。`Ctrl+P` → **Package: Install from URL** に
このリポジトリの URL (`https://github.com/kobago/fresh-fui-theme`) かローカルのディレクトリを渡す。
`package.json` が `theme-pack` として 3 テーマを登録する。

文字はディスプレイ書体を使えないので、端末のフォントを Share Tech Mono にすると様式に近づく。

## 色の割り当て

| 箇所 | 色 |
|---|---|
| エディタの地 | `code_bg` = bg_deep を text へ 10 % 寄せた色 (zed / vscode と同じ) |
| メニュー・タブ列・ステータスバー | bg_deep。ファイルエクスプローラー・ポップアップ・プロンプトは bg_panel |
| 枠・区切り線・ガター区切り | accent_dim (文字には使わない) |
| フォーカス・選択・アクティブタブ・フォルダ名 | accent。選択の塗りは accent α0.35 (一覧は α0.22) を地に合成した色 |
| 行番号・補助テキスト | text_dim (コード面では text へ 10 % 寄せた `code_dim`) |
| 構文 | keyword / operator = accent、function / type = accent の明色、string = ok、数値・定数・属性 = warn。すべて text_dim へ 35 % 寄せて鎮静化。danger は使わない |
| 意味色 | git の追加 = ok、変更 = warn、削除・衝突 = danger。ステータスバーの警告数 / エラー数だけ warn / danger のベタ塗り (見逃させない) |
| 検索 | 一致 = warn α0.30、現在の一致 = warn ベタ |
| ファイルアイコン | text_dim の単色 (内蔵の多色アイコンを使わない) |

端末には α が無いので、デザインシステムの「accent α N over X」はすべて `mix(X, accent, N)` で不透明色に焼き込んでいる。

`chrome` は角を直角のまま (タブやステータスバーの丸 / 斜めキャップを付けない)、区切りは様式の ` :: ` と `│` だけにしている。

## パレット (`build.py` / FUI デザインシステムの `tokens.json` と同じ値)

| token | CYAN | AMBER | GREEN |
|---|---|---|---|
| accent / accent_dim | `#00E5FF` / `#00788C` | `#FFB020` / `#8C6010` | `#46FF8C` / `#1E8246` |
| warn / danger / ok | `#FFAA28` / `#FF465A` / `#50FFA0` | `#00E5FF` / `#FF465A` / `#50FFA0` | `#FFAA28` / `#FF465A` / `#00E5FF` |
| text / text_dim | `#AAE6F0` / `#5A8C9B` | `#F0DCB4` / `#96825A` | `#B4F0C8` / `#5A966E` |
| bg_deep / bg_panel | `#060C12` / `#0A1620` | `#120C04` / `#1E1608` | `#041008` / `#081C0E` |

`build.py` は生成時にコントラストを検査し、本文色・意味色・構文色が各地の上で 4.5:1 を下回ると警告を出す。

## ビルド

```sh
python3 build.py      # themes/fui-*.json と package.json を書き出す
```

生成物 (`themes/`、`package.json`) もコミットする。Fresh が git の URL から直接インストールできるようにするため。

`editor.conflict_ours_bg` などマージ衝突の 3 色は Fresh 0.5.10 が未知のキーとして警告するので出力していない
(リポジトリの main にはある)。Fresh が対応したら `build.py` の `editor()` に戻す。

## ライセンス

MIT (`LICENSE`)。
