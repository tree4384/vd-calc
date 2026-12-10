# このリポジトリで作業するClaudeへ

電圧降下アプリ(GitHub Pagesで公開しているアプリ)です。持ち主はタイチ。

## アプリを更新したら、Googleドライブにバックアップする
タイチの希望で、アプリを更新して main に push したら、そのたびに Googleドライブ「電気 › アプリ」へ zip でバックアップします。
ドライブへの保存はバックアップページ(Claudeのアーティファクト)が行います。ページを開くと、まだの分を自動でドライブに保存し、同じアプリの古いzipをゴミ箱に移します。

- バックアップページ: https://claude.ai/artifact/Rzjzq7G4T7dycu5ozNWEAi
- このリポジトリの key: `vd-calc` / アプリ名: `電圧降下アプリ`
- もう一方のアプリ: tree4384/conduit(conduit・電線管選定アプリ)、tree4384/vd-calc(vd-calc・電圧降下アプリ)

手順(push したあと):
1. 下のスクリプトで zip を作り、ページのデータ置き場に入れる JSON を作る(REPO_DIR はこのリポジトリのパス)。
2. ArtifactData ツールの action "batch" で、url にバックアップページのURLを入れ、writes に
   中身 `{op:"set", collection:"backup_parts", doc_id:"<id>-<番号>", file_path:"<out>/<id>-<番号>.json"}` を全部、
   最後に目録 `{op:"set", collection:"backups", doc_id:"<id>", file_path:"<out>/<id>.json"}` を入れて書き込む。
   中身は必ず file_path で渡す(書き写さない)。id は「key-更新番号の先頭7文字」。
3. Artifact ツールの action "open" でバックアップページを開く。タイチの画面でページが動いて、ドライブに保存される。
4. 少し待って ArtifactData の list で collection "saved" にその id が入ったか確かめる。入っていなければ、ページを開いてもらうよう一言伝える。

zip の中身を書き写して Googleドライブに直接アップロードしないこと(1文字でも間違えると壊れたファイルが黙って保存されるため)。

```bash
set -e; KEY=vd-calc; APP=電圧降下アプリ; REPO_DIR=/home/claude/vd-calc
W=$(mktemp -d); SHA=$(git -C $REPO_DIR rev-parse HEAD)
WHEN=$(TZ=Asia/Tokyo git -C $REPO_DIR log -1 --date=format-local:'%Y-%m-%d_%H%M' --format=%cd); MSG=$(git -C $REPO_DIR log -1 --format=%s)
git -C $REPO_DIR archive --format=zip -9 --prefix=$KEY/ -o $W/b.zip HEAD
python3 - "$W" "$KEY" "tree4384/$KEY" "$APP" "$SHA" "$WHEN" "$MSG" <<'PY'
import base64,hashlib,json,os,sys,time
w,key,repo,app,sha,when,msg=sys.argv[1:]
z=open(w+'/b.zip','rb').read(); b=base64.b64encode(z).decode()
bid=key+'-'+sha[:7]; os.makedirs(w+'/out',exist_ok=True)
parts=[b[i:i+150000] for i in range(0,len(b),150000)]
for k,p in enumerate(parts): json.dump({'data':p},open(f'{w}/out/{bid}-{k}.json','w'))
meta={'repo':repo,'app':app,'sha':sha,'date':when,'msg':msg,'size':len(z),'md5':hashlib.md5(z).hexdigest(),'name':f'{app}_{when}_{sha[:7]}.zip','parts':len(parts),'created':int(time.time()*1000)}
json.dump(meta,open(f'{w}/out/{bid}.json','w'),ensure_ascii=False)
print(bid,len(parts),w+'/out')
PY
```

## 見た目(デザイン層)
- index.html の </head> の直前にある `<style id="ds">` が4つのアプリ共通の見た目(iPhoneの設定アプリ風: グレーの背景・白いカード・塗りの入力欄・白いつまみの切り替え・すりガラスの下のバー)。それより上のCSSの色や形を上書きしている。
- 4つのアプリで中身をそろえる。違うのはアクセント色だけ(このアプリは #1d64c8(ダーク #5aa2ff))。電圧降下=青、配管選定=緑、区画貫通選定=赤茶、写真台帳=オレンジ(アイコンの色に合わせた)。
- デザイン層には、ボタンのマーク(id ごとに --bi、文字の左)、条件・補正・比較管種・備考のマーク(歯車・つまみ・管・えんぴつ)、目立たない「たたむ/閉じる」(.secx はうすい小さな文字だけ)、閉じている条件ボタン(.optc)はうすい文字、入っていない必須欄の赤(.need / .needm「ここを入力してください」)も入っている。
- タイチの方針(2026-12-06): 直すときは、4つのアプリ(電圧降下・配管選定・区画貫通選定・施工写真台帳)で同じようなところがあれば、基本的に全部に同じ直しを入れる。ボタンなどの文言は短く(「〜する」は付けない。例: 複製する→コピー、削除する→削除)。
- 2026-12-07 ボタンの文言を短くした(計算する→計算、PDFを保存→PDF、Excelで保存→Excel、DXFで保存→DXF、拡大して見る→拡大、データを書き出す→書き出し、写真台帳を作成→台帳作成、この工事をリセット→リセット など)。このメモの古い文言(「計算する」など)は今の短い文言に読みかえる。
- タイチの方針: 画面はむだに縦に長くしない(ボタンを縦に1つずつ並べない、ラベルは要らなければ欄の中に小さく、「たたむ」は条件・補正・備考の行の右端など)。
- 欄の名前は欄の中に小さく出す(.f の label を欄の中へ。件名の表 .pjcard は除く)。計算書の PDF・Excel・DXF・拡大(.pvbtns)は横1列。カードの「…」メニューはやめ、「複製」「削除」を上下の小さいボタンで常に出す(削除は2回押し)。横スワイプで最後のカードの先(.rcadd)まで行くと自動で追加(swipeAdd)。
- 色を変えるときは上の :root の変数ではなく、`<style id="ds">` の変数を直す。どれかのアプリで直したら、ほかの3つも同じように直す。

## 計算結果のカード表示
- 狭い画面(700px以下)では、計算結果(#rt 低圧・#hrt 高圧)を回路ごとのカード(rcCardsL / rcCardsH)で見せる。表(table、.rtw の中)は同じ箱に入っていて、スマホでは隠す。広い画面はいつも表。
- カードの下の「詳しく見る」(.rdet)を押すと、計算書(#pv / #hpv)を全画面の拡大表示(ZV.open、2本指で拡大・ダブルタップ)で開く。
- NGのカードには「OKにするには」(fixL / rcFix)で、電線を何以上に・遮断器を何Aに などの直し方を出す。
- 表をコピー(LASTTSV)・PDF・Excel・計算書は今までどおり表のデータから作る。表の列を変えたらカードにも反映する。

## 選択画面(ホイール)
- ホイールは1行42px(WIH)・7行分の高さで、まん中の上下に3つずつ見える。ぼかし・傾きはなし(重くなるため。タイチの希望でぼかしもいらない)。まん中の項目だけ太字・色付き(pkWLook は変わった2つだけ書きかえる)。
- 選択画面(pkOpen)は、iPhoneの日付や都道府県の選び方のような「指で回すホイール」(PKW=true、pkWRender など)。段(種別・サイズ・条数・敷設方法)を左から横に並べて1画面で回し、まん中の帯に来たものが選ばれる。「決定」で確定(まん中の項目をもう一度タップしても決定)。
- 左の列を回して止めると、右の列の中身を作り直し(今の値が無ければ先頭=自動など)、次の列に色(.cur)を付けて「次はここ」を見せる。
- 低圧の幹線は「ケーブル(種別・サイズ・条数・敷設方法を1つのボタン、.it2)」と「こう長(欄の中に小さいラベル、.lenf)」を横1段(.cabline)に並べる。敷設方法の単独ボタンはなし。
- 低圧のケーブルは4列(種別・サイズ・条数・敷設方法)。決定したら、こう長の入力欄へ進む。高圧の敷設方法はふつうの選択欄のまま。
- 配管選定・区画貫通選定アプリにも同じホイールを入れている(操作を3つのアプリでそろえる)。

## 必須の欄
- 「計算する」を押したとき、入っていない必須の欄(needCheck。電圧降下は負荷・こう長・電圧、配管・区画貫通はケーブル/貫通物と本数)を赤くして「ここを入力してください」を出し、そこまで画面を動かす。入れたら消える。

## そのほか
- アプリを更新したら sw.js の CACHE の番号を1つ上げる(iPhoneのホーム画面アプリに新しい版を届けるため)。

## ダッシュボード風の見た目と仕組み(2026-12-10〜)
- タイチの希望で、レーベンの会計ダッシュボードのような見た目・仕組みにした。ダークは SolidCraft(CADアプリ)のような濃いスレート。
- `<style id="ds">` のすぐあとに `<style id="ds-dash">`(色・字体・カード・プルダウン・結果の一覧とバー)と `<script id="ds-dash-js">`(gbBar・RCOPEN・dselInit。4つのアプリで共通)を置いている。色を直すときは ds-dash の変数を直す。
- このアプリだけの部品は `<script id="ds-dash-vd">`(rsumHTML: まとめの文と数字カード3つ、rcRow: タップで開く一覧の行、rcAmp: 許容電流に対する横棒)。
- 低圧・高圧の切り替えはタブ(.tabs は隠して残す)をやめてプルダウン(#vSel / #vMenu)。メニューの項目は元のタブ(tabLv / tabHv)を押す。
- 計算結果(スマホ): 上にまとめ(.rsum)、回路は1行ずつ(.rcc の .rrow)で、電線・ブレーカーと「電圧降下と許容の線」の横棒を出す。タップで中身(.rdx2)が開く。1回路だけのとき・NG・要確認は最初から開く。開いたタイル(.rcg)は行と同じなので隠している。
- 4つのアプリで同じ見た目・仕組みにそろえる(配管選定・区画貫通選定・写真台帳にも同じ ds-dash を入れる)。
