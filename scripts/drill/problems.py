"""ドリルの問題を書く場所。

  python3 scripts/drill/problems.py   … problems.src.json を書き出す
  npm run drill:check                 … ブラウザの Python（Pyodide）で全問を実行して答えを確かめ、
                                        実行結果を入れた drill/problems.json を作る

kind:
  predict … 出力を予想する（choices と answer=正解の番号。answerImage は画像の色を問う問題の正解の色）
  bug     … バグのある行を当てる（answer=正解の行番号のリスト、fixed=直したコード）
  edit    … 書き換えて実行する（expected=期待する出力、fixed=解答例）
group: 基礎 / numpy / pandas / OpenCV
"""
import json, os, textwrap

P = []
GROUP = "基礎"

def add(**kw):
    for k in ("code", "fixed"):
        if k in kw:
            kw[k] = textwrap.dedent(kw[k]).strip("\n")
    kw.setdefault("group", GROUP)
    P.append(kw)

# ---------- 出力を予想する ----------
add(kind="predict", topic="f文字列", title="f文字列の中の式",
    prompt="何が表示される？",
    code='''
    name = "Mika"
    age = 19
    print(f"{name}は{age + 1}歳になる")
    ''',
    choices=["Mikaは20歳になる", "{name}は{age + 1}歳になる", "Mikaは19 + 1歳になる", "エラーになる"],
    answer=0,
    explain="文字列の前に f を付けると、{ } の中が式として計算されて埋め込まれる。age + 1 も計算されるので 20 になる。f を付け忘れると、2番目の選択肢のように { } がそのまま表示される。")

add(kind="predict", topic="f文字列", title="桁数をそろえる書式",
    prompt="何が表示される？",
    code='''
    x = 3.14159
    print(f"{x:.2f}")
    print(f"{7:03d}")
    ''',
    choices=["3.14\n007", "3.14159\n7", "3.1\n007", "3.14\n7"],
    answer=0,
    explain="{ } の中で : の後ろに書式を書ける。.2f は「小数点以下2桁」、03d は「3桁にそろえて、足りない分を 0 で埋める」という意味。")

add(kind="predict", topic="リストの参照", title="b = a のあとで b を変える",
    prompt="何が表示される？",
    code='''
    a = [1, 2, 3]
    b = a
    b.append(4)
    print(a)
    ''',
    choices=["[1, 2, 3]", "[1, 2, 3, 4]", "[4]", "エラーになる"],
    answer=1,
    explain="b = a はリストをコピーしない。a と b は同じ1つのリストを指す2つの名前になる。だから b に追加すると a から見ても増えている。")

add(kind="predict", topic="リストの参照", title="[:] でコピーする",
    prompt="何が表示される？",
    code='''
    a = [1, 2, 3]
    b = a[:]
    b.append(4)
    print(a, b)
    ''',
    choices=["[1, 2, 3, 4] [1, 2, 3, 4]", "[1, 2, 3] [1, 2, 3, 4]", "[1, 2, 3] [4]", "エラーになる"],
    answer=1,
    explain="a[:] は「最初から最後まで切り出す」スライスで、新しいリストを作る。b は別のリストなので、b に追加しても a は変わらない。a.copy() や list(a) でも同じことができる。")

add(kind="predict", topic="メソッドの戻り値", title="sort() の戻り値",
    prompt="何が表示される？",
    code='''
    nums = [3, 1, 2]
    result = nums.sort()
    print(result)
    ''',
    choices=["[1, 2, 3]", "[3, 1, 2]", "None", "エラーになる"],
    answer=2,
    explain="list.sort() はリストそのものを並べ替えて、何も返さない（None を返す）。並べ替えた新しいリストがほしいときは sorted(nums) を使う。")

add(kind="predict", topic="スライス", title="文字列のスライス",
    prompt="何が表示される？",
    code='''
    s = "python"
    print(s[1:4], s[-2:], s[::2])
    ''',
    choices=["yth on pto", "pyt on pto", "ytho on yhn", "yth n pto"],
    answer=0,
    explain="s[1:4] は 1番目から 4番目の手前まで（y, t, h）。s[-2:] は後ろから2文字目から最後まで。s[::2] は 1つ飛ばし（p, t, o）。番号は 0 から数え、終わりの番号は含まない。")

add(kind="predict", topic="演算子", title="// と % と負の数",
    prompt="何が表示される？",
    code='''
    print(7 // 2, 7 % 2, -7 // 2)
    ''',
    choices=["3 1 -3", "3 1 -4", "3.5 1 -3.5", "3 1 -3.5"],
    answer=1,
    explain="// は「小さいほうへ切り捨てる」割り算。-7 / 2 は -3.5 で、小さいほうへ切り捨てると -4 になる。0 に近いほうへではない点に注意。")

add(kind="predict", topic="条件式", title="and と or が返すもの",
    prompt="何が表示される？",
    code='''
    print(0 or "なし")
    print("a" and "b")
    ''',
    choices=["なし\nb", "False\nTrue", "True\nb", "なし\nTrue"],
    answer=0,
    explain="or は左が偽（0, \"\", [], None など）なら右の値を、真なら左の値をそのまま返す。and は左が真なら右の値を返す。True や False に変換されるわけではない。")

add(kind="predict", topic="関数", title="デフォルト引数のリスト",
    prompt="何が表示される？",
    code='''
    def add(x, box=[]):
        box.append(x)
        return box

    print(add(1))
    print(add(2))
    ''',
    choices=["[1]\n[2]", "[1]\n[1, 2]", "[1, 2]\n[1, 2]", "エラーになる"],
    answer=1,
    explain="デフォルト引数の [] は、関数を定義したときに1回だけ作られる。呼ぶたびに新しく作られるわけではないので、2回目は前回のリストに追加される。")

add(kind="predict", topic="内包表記", title="条件つきの内包表記",
    prompt="何が表示される？",
    code='''
    print([n * n for n in range(5) if n % 2 == 1])
    ''',
    choices=["[1, 9]", "[0, 4, 16]", "[1, 9, 25]", "[1, 3]"],
    answer=0,
    explain="range(5) は 0〜4。そのうち奇数（1 と 3）だけを選んで 2乗するので [1, 9]。5 は range(5) に含まれない。")

add(kind="predict", topic="辞書", title="get() と for で回す辞書",
    prompt="何が表示される？",
    code='''
    scores = {"国語": 70, "数学": 85}
    print(scores.get("英語", 0))
    for k in scores:
        print(k)
    ''',
    choices=["0\n国語\n数学", "None\n国語\n数学", "エラーになる（KeyError）", "0\n70\n85"],
    answer=0,
    explain="get(キー, 既定値) は、キーがなければ既定値を返すので KeyError にならない。辞書を for で回すと、値ではなくキーが順に出てくる。値もほしいときは scores.items() を使う。")

add(kind="predict", topic="リストの参照", title="[[0] * 3] * 2 の罠",
    prompt="何が表示される？",
    code='''
    grid = [[0] * 3] * 2
    grid[0][0] = 1
    print(grid)
    ''',
    choices=["[[1, 0, 0], [0, 0, 0]]", "[[1, 0, 0], [1, 0, 0]]", "[[1, 1, 1], [0, 0, 0]]", "エラーになる"],
    answer=1,
    explain="外側の * 2 は、同じ内側リストを2回並べるだけでコピーしない。2行とも同じリストなので、片方を変えると両方変わる。[[0] * 3 for _ in range(2)] と書けば別々のリストになる。")

add(kind="predict", topic="スコープ", title="関数の中で外の変数を増やす",
    prompt="何が表示される？",
    code='''
    count = 0
    def up():
        count += 1
    up()
    print(count)
    ''',
    choices=["0", "1", "エラーになる（UnboundLocalError）", "None"],
    answer=2,
    explain="関数の中で count に代入すると、Python はその関数の中の count（ローカル変数）だと判断する。まだ値がないローカル変数に 1 を足そうとしてエラーになる。外の変数を書き換えたいなら関数の中で global count と書く。ただ、値を引数で受け取って return で返すほうが分かりやすい。")

add(kind="predict", topic="例外処理", title="finally が動くタイミング",
    prompt="何が表示される？",
    code='''
    def f(x):
        try:
            r = 10 / x
        except ZeroDivisionError:
            return "ゼロ"
        else:
            return "OK"
        finally:
            print("終わり")

    print(f(0))
    ''',
    choices=["ゼロ\n終わり", "終わり\nゼロ", "ゼロ", "終わり\nOK"],
    answer=1,
    explain="finally は return で関数を抜ける直前にも必ず動く。だから「終わり」が先に表示され、そのあと戻り値の「ゼロ」が print される。")

add(kind="predict", topic="文字列", title="upper() したのに",
    prompt="何が表示される？",
    code='''
    s = "cat"
    s.upper()
    print(s)
    ''',
    choices=["cat", "CAT", "None", "エラーになる"],
    answer=0,
    explain="文字列は変更できない（イミュータブル）。upper() は大文字にした新しい文字列を返すだけで、s は変わらない。s = s.upper() と代入し直す必要がある。")

# ---------- バグ探し ----------
add(kind="bug", topic="繰り返し", title="平均がおかしい",
    prompt="平均の 80.0 を出したいのに、違う数が出る。おかしいのは何行目？",
    code='''
    scores = [80, 90, 70]
    total = 0
    for s in scores:
        total = s
    print(total / len(scores))
    ''',
    answer=[4],
    fixed='''
    scores = [80, 90, 70]
    total = 0
    for s in scores:
        total += s
    print(total / len(scores))
    ''',
    explain="total = s では毎回上書きされ、最後の 70 しか残らない。足していくには total += s と書く。sum(scores) を使えば for 自体いらない。")

add(kind="bug", topic="繰り返し", title="1から10までの合計",
    prompt="1から10までの合計 55 を出したいのに 45 になる。おかしいのは何行目？",
    code='''
    total = 0
    for i in range(1, 10):
        total += i
    print(total)
    ''',
    answer=[2],
    fixed='''
    total = 0
    for i in range(1, 11):
        total += i
    print(total)
    ''',
    explain="range(1, 10) は 1〜9 で、10 を含まない。終わりの数は「その手前まで」なので range(1, 11) にする。")

add(kind="bug", topic="f文字列", title="名前が入らない",
    prompt="「こんにちは、Mikaさん」と出したいのに、そうならない。おかしいのは何行目？",
    code='''
    name = "Mika"
    print("こんにちは、{name}さん")
    ''',
    answer=[2],
    fixed='''
    name = "Mika"
    print(f"こんにちは、{name}さん")
    ''',
    explain="文字列の前の f を忘れている。f がないと { } はただの文字として表示される。")

add(kind="bug", topic="メソッドの戻り値", title="並べ替えたらエラー",
    prompt="一番小さい数 3 を表示したいのにエラーになる。おかしいのは何行目？",
    code='''
    nums = [5, 3, 8]
    nums = nums.sort()
    print(nums[0])
    ''',
    answer=[2],
    fixed='''
    nums = [5, 3, 8]
    nums.sort()
    print(nums[0])
    ''',
    explain="sort() は None を返すので、nums = nums.sort() で nums が None になってしまう。nums.sort() だけ書くか、nums = sorted(nums) にする。一番小さい数だけなら min(nums) でもよい。")

add(kind="bug", topic="辞書", title="数を数えたい",
    prompt="文字ごとの数 {'a': 2, 'b': 1} を出したいのにエラーになる。おかしいのは何行目？",
    code='''
    words = ["a", "b", "a"]
    count = {}
    for w in words:
        count[w] += 1
    print(count)
    ''',
    answer=[4],
    fixed='''
    words = ["a", "b", "a"]
    count = {}
    for w in words:
        count[w] = count.get(w, 0) + 1
    print(count)
    ''',
    explain="最初は count に \"a\" のキーがないので、count[w] を読もうとして KeyError になる。get(w, 0) で「なければ 0」として足す。")

add(kind="bug", topic="繰り返し", title="2 を全部消したい",
    prompt="2 を全部消して [1, 3] にしたいのに、2 が残る。おかしいのは何行目？",
    code='''
    nums = [1, 2, 2, 3]
    for n in nums:
        if n == 2:
            nums.remove(n)
    print(nums)
    ''',
    answer=[2, 4],
    fixed='''
    nums = [1, 2, 2, 3]
    nums = [n for n in nums if n != 2]
    print(nums)
    ''',
    explain="for で回している最中にそのリストから要素を消すと、要素が前に詰まって次の 2 が飛ばされる。消したいものを除いた新しいリストを内包表記で作るのが安全。for n in nums[:] のようにコピーを回してもよい。")

add(kind="bug", topic="関数", title="前の結果が残る",
    prompt="1回目は ['りんご']、2回目は ['みかん'] と出したいのに、2回目に前の分が残る。おかしいのは何行目？",
    code='''
    def add_item(item, items=[]):
        items.append(item)
        return items

    print(add_item("りんご"))
    print(add_item("みかん"))
    ''',
    answer=[1],
    fixed='''
    def add_item(item, items=None):
        if items is None:
            items = []
        items.append(item)
        return items

    print(add_item("りんご"))
    print(add_item("みかん"))
    ''',
    explain="デフォルト引数の [] は1回しか作られないので、呼ぶたびに同じリストに追加される。既定値を None にして、関数の中で新しいリストを作る。")

add(kind="bug", topic="演算子", title="お菓子を分ける",
    prompt="「1人3個、余り1個」と出したいのに、小数が出る。おかしいのは何行目？",
    code='''
    n = 10
    people = 3
    each = n / people
    rest = n % people
    print(f"1人{each}個、余り{rest}個")
    ''',
    answer=[3],
    fixed='''
    n = 10
    people = 3
    each = n // people
    rest = n % people
    print(f"1人{each}個、余り{rest}個")
    ''',
    explain="/ は割り切れなくても小数で答える割り算。整数の商がほしいときは // を使う。divmod(n, people) で商と余りをまとめて受け取ることもできる。")

# ---------- 書き換えて実行 ----------
add(kind="edit", topic="f文字列", title="値段を表示する",
    prompt="f文字列を使って「ノートを3冊で450円」と表示しよう。450 は計算で出すこと。",
    code='''
    item = "ノート"
    price = 150
    count = 3
    print()
    ''',
    expected="ノートを3冊で450円",
    fixed='''
    item = "ノート"
    price = 150
    count = 3
    print(f"{item}を{count}冊で{price * count}円")
    ''',
    explain="{ } の中には変数だけでなく price * count のような式も書ける。")

add(kind="edit", topic="f文字列", title="小数第2位まで",
    prompt="pi を「3.14」と表示しよう。",
    code='''
    pi = 3.14159
    print(pi)
    ''',
    expected="3.14",
    fixed='''
    pi = 3.14159
    print(f"{pi:.2f}")
    ''',
    explain=":.2f で小数点以下2桁になる。round(pi, 2) でも 3.14 になるが、round(2.5) が 2 になるなど丸め方に癖がある。表示だけなら書式指定を使うほうが確実。")

add(kind="edit", topic="内包表記", title="偶数だけ2倍",
    prompt="nums の偶数だけを2倍にしたリスト [4, 8, 12] を、内包表記の1行で作ろう。",
    code='''
    nums = [1, 2, 3, 4, 5, 6]
    result = []
    print(result)
    ''',
    expected="[4, 8, 12]",
    fixed='''
    nums = [1, 2, 3, 4, 5, 6]
    result = [n * 2 for n in nums if n % 2 == 0]
    print(result)
    ''',
    explain="[式 for 変数 in リスト if 条件] の形。for で回して append するのと同じことを1行で書ける。")

add(kind="edit", topic="繰り返し", title="番号つきで表示",
    prompt="次のように表示しよう。\n1: 佐藤\n2: 鈴木\n3: 高橋",
    code='''
    members = ["佐藤", "鈴木", "高橋"]
    for m in members:
        print(m)
    ''',
    expected="1: 佐藤\n2: 鈴木\n3: 高橋",
    fixed='''
    members = ["佐藤", "鈴木", "高橋"]
    for i, m in enumerate(members, 1):
        print(f"{i}: {m}")
    ''',
    explain="enumerate(リスト, 1) を使うと、1 から始まる番号と要素を同時に受け取れる。番号用の変数を自分で増やす必要がなくなる。")

add(kind="edit", topic="繰り返し", title="70点以上の科目",
    prompt="70点以上の科目だけを「国語: 72」の形で表示しよう。zip を使うと2つのリストを同時に回せる。",
    code='''
    names = ["国語", "数学", "英語"]
    scores = [72, 88, 65]
    ''',
    expected="国語: 72\n数学: 88",
    fixed='''
    names = ["国語", "数学", "英語"]
    scores = [72, 88, 65]
    for name, score in zip(names, scores):
        if score >= 70:
            print(f"{name}: {score}")
    ''',
    explain="zip(a, b) は2つのリストの同じ位置の要素をペアにして順に返す。range(len(names)) で番号を回すより読みやすい。")

add(kind="edit", topic="辞書", title="文字を数える",
    prompt="text の文字ごとの出現回数を辞書にして {'b': 1, 'a': 3, 'n': 2} と表示しよう。",
    code='''
    text = "banana"
    count = {}
    print(count)
    ''',
    expected="{'b': 1, 'a': 3, 'n': 2}",
    fixed='''
    text = "banana"
    count = {}
    for c in text:
        count[c] = count.get(c, 0) + 1
    print(count)
    ''',
    explain="文字列も for で1文字ずつ回せる。get(c, 0) で「まだなければ 0」として足していく。辞書は追加した順にキーが並ぶ。")

add(kind="edit", topic="関数", title="成績をつける関数",
    prompt="点数を受け取り、80以上なら \"A\"、60以上なら \"B\"、それ以外は \"C\" を返す関数 grade を完成させよう。",
    code='''
    def grade(score):
        pass

    print(grade(85), grade(60), grade(30))
    ''',
    expected="A B C",
    fixed='''
    def grade(score):
        if score >= 80:
            return "A"
        elif score >= 60:
            return "B"
        else:
            return "C"

    print(grade(85), grade(60), grade(30))
    ''',
    explain="上から順に判定されるので、80以上を先に調べれば、elif の時点で「80未満」は確定している。60 <= score < 80 と書く必要はない。")

add(kind="edit", topic="並べ替え", title="文字数の短い順",
    prompt="words を文字数の短い順に並べて ['fig', 'kiwi', 'apple', 'banana'] と表示しよう。",
    code='''
    words = ["apple", "fig", "banana", "kiwi"]
    print(words)
    ''',
    expected="['fig', 'kiwi', 'apple', 'banana']",
    fixed='''
    words = ["apple", "fig", "banana", "kiwi"]
    print(sorted(words, key=len))
    ''',
    explain="sorted の key に関数を渡すと、その関数の結果で比べて並べる。key=len なら長さの順になる。")

add(kind="edit", topic="再帰", title="再帰で階乗",
    prompt="n の階乗（5なら 5×4×3×2×1 = 120）を、関数が自分自身を呼ぶ「再帰」で計算しよう。",
    code='''
    def fact(n):
        pass

    print(fact(5))
    ''',
    expected="120",
    fixed='''
    def fact(n):
        if n <= 1:
            return 1
        return n * fact(n - 1)

    print(fact(5))
    ''',
    explain="再帰は「止まる条件」と「1つ小さい問題に任せる部分」の2つで作る。止まる条件を忘れると、自分を呼び続けてエラーになる。")



# ==================== numpy ====================
GROUP = "numpy"

add(kind="predict", topic="配列の形", title="shape と ndim と size",
    prompt="何が表示される？",
    code='''
    import numpy as np
    a = np.array([[1, 2, 3], [4, 5, 6]])
    print(a.shape, a.ndim, a.size)
    ''',
    choices=["(2, 3) 2 6", "(3, 2) 2 6", "(2, 3) 6 2", "(6,) 1 6"],
    answer=0,
    explain="shape は（行数, 列数）。ndim は次元の数（ここでは2次元）、size は要素の総数。[ ] の入れ子の外側が行になる。")

add(kind="predict", topic="軸（axis）", title="axis=0 と axis=1",
    prompt="何が表示される？",
    code='''
    import numpy as np
    a = np.array([[1, 2, 3],
                  [4, 5, 6]])
    print(a.sum(axis=0))
    print(a.sum(axis=1))
    ''',
    choices=["[5 7 9]\n[ 6 15]", "[ 6 15]\n[5 7 9]", "21\n21", "[5 7 9]\n[6 15]"],
    answer=0,
    explain="axis=0 は「縦方向に（行をまたいで）」まとめるので列ごとの合計、axis=1 は「横方向に」まとめるので行ごとの合計になる。指定した軸がつぶれて消える、と覚えるとよい。[ 6 15] の空白は、桁数をそろえるために numpy が入れたもの。")

add(kind="predict", topic="配列の形", title="reshape の並び順",
    prompt="何が表示される？",
    code='''
    import numpy as np
    a = np.arange(6)
    print(a.reshape(2, 3))
    ''',
    choices=["[[0 1 2]\n [3 4 5]]", "[[0 1]\n [2 3]\n [4 5]]", "[[0 2 4]\n [1 3 5]]", "エラーになる"],
    answer=0,
    explain="np.arange(6) は 0〜5。reshape(2, 3) は前から順に1行ずつ詰めて2行3列にする。要素の数（6 = 2×3）が合わないとエラーになる。")

add(kind="predict", topic="ブロードキャスト", title="行と1次元配列のかけ算",
    prompt="何が表示される？",
    code='''
    import numpy as np
    a = np.array([[1, 2, 3],
                  [4, 5, 6]])
    print(a * np.array([10, 0, 1]))
    ''',
    choices=["[[10  0  3]\n [40  0  6]]", "[[10 20 30]\n [ 0  0  0]]", "エラーになる", "[[10  0  3]\n [ 4  5  6]]"],
    answer=0,
    explain="形の違う配列どうしでも、足りない向きに引き伸ばして計算してくれる（ブロードキャスト）。[10, 0, 1] が各行に同じようにかけられるので、列ごとに 10倍・0倍・1倍になる。")

add(kind="predict", topic="ビューとコピー", title="スライスを書き換えると",
    prompt="何が表示される？",
    code='''
    import numpy as np
    a = np.array([1, 2, 3, 4])
    b = a[1:3]
    b[0] = 99
    print(a)
    ''',
    choices=["[ 1 99  3  4]", "[1 2 3 4]", "[99  2  3  4]", "エラーになる"],
    answer=0,
    explain="Python のリストのスライスはコピーを作るが、numpy のスライスは元の配列を「のぞく窓」（ビュー）になる。b を書き換えると a も変わる。別物にしたいときは a[1:3].copy() と書く。")

add(kind="predict", topic="条件で取り出す", title="a[a > 4]",
    prompt="何が表示される？",
    code='''
    import numpy as np
    a = np.array([3, 8, 1, 9, 5])
    print(a > 4)
    print(a[a > 4])
    print((a > 4).sum())
    ''',
    choices=["[False  True False  True  True]\n[8 9 5]\n3", "[8 9 5]\n[8 9 5]\n22", "[False  True False  True  True]\n[8 9 5]\n22", "[1 3 4]\n[8 9 5]\n3"],
    answer=0,
    explain="a > 4 は要素ごとに True/False を並べた配列を作る。それを [ ] に入れると True の位置だけ取り出せる。True は 1 として数えられるので、sum() で条件に合う個数が分かる。")

add(kind="predict", topic="型（dtype）", title="整数の配列に小数を入れる",
    prompt="何が表示される？",
    code='''
    import numpy as np
    a = np.array([1, 2, 3])
    a[0] = 2.7
    print(a)
    ''',
    choices=["[2 2 3]", "[2.7 2.  3. ]", "[3 2 3]", "エラーになる"],
    answer=0,
    explain="numpy の配列は、全要素が同じ型（dtype）。整数の配列に 2.7 を入れると、四捨五入ではなく小数点以下が切り捨てられて 2 になる。小数を扱いたいなら最初に np.array([1.0, 2, 3]) や dtype=float で作る。")

add(kind="predict", topic="取り出し方", title="2次元配列の取り出し",
    prompt="何が表示される？",
    code='''
    import numpy as np
    a = np.arange(12).reshape(3, 4)
    print(a)
    print(a[1, 2], a[:, 1])
    ''',
    choices=["[[ 0  1  2  3]\n [ 4  5  6  7]\n [ 8  9 10 11]]\n6 [1 5 9]", "[[ 0  1  2  3]\n [ 4  5  6  7]\n [ 8  9 10 11]]\n9 [4 5 6 7]", "[[ 0  1  2  3]\n [ 4  5  6  7]\n [ 8  9 10 11]]\n6 [4 5 6 7]", "[[ 0  1  2  3]\n [ 4  5  6  7]\n [ 8  9 10 11]]\n9 [1 5 9]"],
    answer=0,
    explain="a[行, 列] の順に書く。a[1, 2] は 1行目の 2列目（どちらも 0 から数える）で 6。a[:, 1] の : は「全部の行」なので、1列目を縦に取り出して [1 5 9] になる。")

add(kind="bug", topic="軸（axis）", title="科目ごとの平均",
    prompt="3人×2科目の点数から、科目ごとの平均 [70. 80.] を出したいのに、違う結果になる。おかしいのは何行目？",
    code='''
    import numpy as np
    scores = np.array([[80, 70],
                       [60, 90],
                       [70, 80]])
    print(scores.mean(axis=1))
    ''',
    answer=[5],
    fixed='''
    import numpy as np
    scores = np.array([[80, 70],
                       [60, 90],
                       [70, 80]])
    print(scores.mean(axis=0))
    ''',
    explain="行が人、列が科目なので、科目ごとの平均は「縦方向（行をまたいで）」まとめる axis=0。axis=1 だと人ごとの平均になる。")

add(kind="bug", topic="ビューとコピー", title="元の配列まで2倍になる",
    prompt="original はそのままで、doubled だけ2倍にしたい。[1 2 3] [2 4 6] と出したいのに、そうならない。おかしいのは何行目？",
    code='''
    import numpy as np
    original = np.array([1, 2, 3])
    doubled = original
    doubled *= 2
    print(original, doubled)
    ''',
    answer=[3],
    fixed='''
    import numpy as np
    original = np.array([1, 2, 3])
    doubled = original.copy()
    doubled *= 2
    print(original, doubled)
    ''',
    explain="doubled = original は同じ配列に別の名前を付けるだけ。*= はその配列をその場で書き換えるので、original も変わる。.copy() で別の配列を作るか、doubled = original * 2 と書く。")

add(kind="bug", topic="配列の形", title="reshape がエラー",
    prompt="0〜9 を2行5列にしたいのにエラーになる。おかしいのは何行目？",
    code='''
    import numpy as np
    a = np.arange(10)
    b = a.reshape(3, 4)
    print(b)
    ''',
    answer=[3],
    fixed='''
    import numpy as np
    a = np.arange(10)
    b = a.reshape(2, 5)
    print(b)
    ''',
    explain="reshape の前後で要素の数は変えられない。10個を 3×4=12 個には並べられない。片方を -1 にすると自動で計算してくれる（a.reshape(2, -1)）。")

add(kind="bug", topic="条件で取り出す", title="2つの条件で絞りたい",
    prompt="2より大きく7より小さい値 [5 3] を取り出したいのにエラーになる。おかしいのは何行目？",
    code='''
    import numpy as np
    a = np.array([1, 5, 8, 3])
    mask = (a > 2) and (a < 7)
    print(a[mask])
    ''',
    answer=[3],
    fixed='''
    import numpy as np
    a = np.array([1, 5, 8, 3])
    mask = (a > 2) & (a < 7)
    print(a[mask])
    ''',
    explain="and や or は True か False の1つの値にしか使えない。配列の要素ごとに組み合わせるときは & （かつ）と | （または）を使う。& は計算の優先順位が高いので、両側の ( ) は省略できない。")

add(kind="edit", topic="配列の形", title="1〜9 を3行3列に",
    prompt="1〜9 を3行3列に並べて表示しよう。",
    code='''
    import numpy as np
    a = np.arange(1, 10)
    print(a)
    ''',
    expected="[[1 2 3]\n [4 5 6]\n [7 8 9]]",
    fixed='''
    import numpy as np
    a = np.arange(1, 10)
    print(a.reshape(3, 3))
    ''',
    explain="reshape(行数, 列数) で形を変える。a.reshape(3, -1) と書いても、列数を自動で決めてくれる。")

add(kind="edit", topic="軸（axis）", title="人ごとの最高点",
    prompt="行が人、列が科目の点数表から、人ごとの最高点 [90 85] を表示しよう。",
    code='''
    import numpy as np
    scores = np.array([[72, 90, 64],
                       [85, 70, 81]])
    print(scores)
    ''',
    expected="[90 85]",
    fixed='''
    import numpy as np
    scores = np.array([[72, 90, 64],
                       [85, 70, 81]])
    print(scores.max(axis=1))
    ''',
    explain="人ごと＝行ごとなので、横方向にまとめる axis=1。どの科目が最高だったかの位置がほしいときは argmax(axis=1) を使う。")

add(kind="edit", topic="条件で取り出す", title="平均以上だけ取り出す",
    prompt="a のうち、平均以上の値だけを取り出して表示しよう。",
    code='''
    import numpy as np
    a = np.array([55, 80, 62, 91, 70])
    print(a.mean())
    ''',
    expected="[80 91]",
    fixed='''
    import numpy as np
    a = np.array([55, 80, 62, 91, 70])
    print(a[a >= a.mean()])
    ''',
    explain="a >= a.mean() で True/False の配列を作り、それで a を絞り込む。for 文を書かずに1行で済むのが numpy のよさ。")

add(kind="edit", topic="条件で取り出す", title="負の数を0にする",
    prompt="a の負の数をすべて 0 に置きかえて表示しよう。",
    code='''
    import numpy as np
    a = np.array([3, -1, 4, -5])
    print(a)
    ''',
    expected="[3 0 4 0]",
    fixed='''
    import numpy as np
    a = np.array([3, -1, 4, -5])
    a[a < 0] = 0
    print(a)
    ''',
    explain="条件で選んだ場所にまとめて代入できる。元の配列を残したいなら np.where(a < 0, 0, a) で新しい配列を作る。")

# ==================== pandas ====================
GROUP = "pandas"
DF = '''
    import pandas as pd
    df = pd.DataFrame({
        "name": ["Sato", "Suzuki", "Takahashi"],
        "math": [60, 85, 77],
        "english": [72, 88, 95],
    })
'''

add(kind="predict", topic="表の形", title="shape と len",
    prompt="何が表示される？",
    code=DF + '''
    print(df.shape, len(df))
    ''',
    choices=["(3, 3) 3", "(3, 3) 9", "(3, 2) 3", "(9,) 3"],
    answer=0,
    explain="shape は（行数, 列数）。name・math・english の3列。len(df) は行数を返す。")

add(kind="predict", topic="loc と iloc", title="loc と iloc の違い",
    prompt="何が表示される？",
    code='''
    import pandas as pd
    s = pd.Series([10, 20, 30], index=[2, 0, 1])
    print(s.loc[0], s.iloc[0])
    ''',
    choices=["20 10", "10 10", "10 20", "20 20"],
    answer=0,
    explain="loc は「ラベル（index の名前）」で、iloc は「上から何番目か」で取り出す。s.loc[0] はラベルが 0 の行（20）、s.iloc[0] は一番上の行（10）。index が 0,1,2 のときは同じに見えるので、違いに気づきにくい。")

add(kind="predict", topic="loc と iloc", title="範囲の終わりは含む？",
    prompt="何が表示される？",
    code='''
    import pandas as pd
    s = pd.Series([1, 2, 3, 4], index=["a", "b", "c", "d"])
    print(s.loc["a":"c"].tolist(), s.iloc[0:2].tolist())
    ''',
    choices=["[1, 2, 3] [1, 2]", "[1, 2] [1, 2]", "[1, 2, 3] [1, 2, 3]", "[1, 2] [1, 2, 3]"],
    answer=0,
    explain="loc の範囲は終わりのラベルを含む。iloc の範囲は Python のスライスと同じで、終わりの番号を含まない。")

add(kind="predict", topic="条件で絞る", title="条件で行を絞る",
    prompt="何が表示される？",
    code=DF + '''
    print(df[df["math"] >= 70]["name"].tolist())
    ''',
    choices=["['Suzuki', 'Takahashi']", "['Sato']", "[False, True, True]", "['Sato', 'Suzuki', 'Takahashi']"],
    answer=0,
    explain="df[\"math\"] >= 70 で行ごとの True/False ができ、df[...] に入れると True の行だけ残る。numpy の a[a > 4] と同じ考え方。")

add(kind="predict", topic="欠損値", title="欠損値のある平均",
    prompt="何が表示される？",
    code='''
    import pandas as pd
    s = pd.Series([10, None, 30])
    print(s.mean(), s.count(), len(s))
    ''',
    choices=["20.0 2 3", "13.333333333333334 3 3", "nan 2 3", "20.0 3 3"],
    answer=0,
    explain="None は欠損値（NaN）として扱われる。mean() は欠損値を飛ばして計算し、count() は欠損でない個数を数える。len() は欠損も含めた行数。")

add(kind="predict", topic="集計", title="groupby で平均",
    prompt="何が表示される？",
    code='''
    import pandas as pd
    df = pd.DataFrame({
        "club": ["soccer", "art", "soccer", "art", "soccer"],
        "score": [60, 80, 70, 90, 80],
    })
    print(df.groupby("club")["score"].mean().to_dict())
    ''',
    choices=["{'art': 85.0, 'soccer': 70.0}", "{'soccer': 70.0, 'art': 85.0}", "{'art': 170, 'soccer': 210}", "{'art': 2, 'soccer': 3}"],
    answer=0,
    explain="groupby(\"club\") で club の値ごとにグループを作り、その中で score の平均を出す。結果は club の名前順（アルファベット順）に並ぶ。")

add(kind="predict", topic="並べ替え", title="sort_values のあとで",
    prompt="何が表示される？",
    code=DF + '''
    df.sort_values("math", ascending=False)
    print(df["name"].tolist())
    ''',
    choices=["['Sato', 'Suzuki', 'Takahashi']", "['Suzuki', 'Takahashi', 'Sato']", "['Sato', 'Takahashi', 'Suzuki']", "None"],
    answer=0,
    explain="sort_values は並べ替えた新しい表を返すだけで、df そのものは変わらない。df = df.sort_values(...) と代入し直す。リストの sort() とは逆なので注意。")

add(kind="predict", topic="集計", title="value_counts",
    prompt="何が表示される？",
    code='''
    import pandas as pd
    s = pd.Series(["A", "B", "A", "C", "A"])
    print(s.value_counts().to_dict())
    ''',
    choices=["{'A': 3, 'B': 1, 'C': 1}", "{'A': 1, 'B': 1, 'C': 1}", "['A', 'B', 'C']", "{'A': 3}"],
    answer=0,
    explain="value_counts() は値ごとの個数を、多い順に数える。アンケートの集計などでよく使う。")

add(kind="bug", topic="条件で絞る", title="両方70点以上の人",
    prompt="数学も英語も70点以上の人を出したいのにエラーになる。おかしいのは何行目？",
    code=DF + '''
    both = df[(df["math"] >= 70) and (df["english"] >= 70)]
    print(both["name"].tolist())
    ''',
    answer=[7],
    fixed=DF + '''
    both = df[(df["math"] >= 70) & (df["english"] >= 70)]
    print(both["name"].tolist())
    ''',
    explain="pandas でも numpy と同じく、行ごとの条件を組み合わせるときは and ではなく & を使う。")

add(kind="bug", topic="欠損値", title="欠損値を消したはずが",
    prompt="欠損値を消して、件数 2 を出したいのに 3 になる。おかしいのは何行目？",
    code='''
    import pandas as pd
    s = pd.Series([10, None, 30])
    s.dropna()
    print(len(s))
    ''',
    answer=[3],
    fixed='''
    import pandas as pd
    s = pd.Series([10, None, 30])
    s = s.dropna()
    print(len(s))
    ''',
    explain="dropna() は欠損値を除いた新しいデータを返すだけで、s は変わらない。s = s.dropna() と代入し直す。")

add(kind="bug", topic="列の取り出し", title="2つの列を取り出したい",
    prompt="math と english の列を取り出して平均を出したいのにエラーになる。おかしいのは何行目？",
    code=DF + '''
    cols = df["math", "english"]
    print(cols.mean().to_dict())
    ''',
    answer=[7],
    fixed=DF + '''
    cols = df[["math", "english"]]
    print(cols.mean().to_dict())
    ''',
    explain="複数の列を取り出すときは、列名のリストを [ ] に入れる（[[ ]] と二重になる）。df[\"math\", \"english\"] だと、(\"math\", \"english\") という1つの列名を探してしまう。")

add(kind="edit", topic="条件で絞る", title="数学70点以上の名前",
    prompt="数学が70点以上の人の名前を、リストで表示しよう。",
    code=DF + '''
    print(df)
    ''',
    expected="['Suzuki', 'Takahashi']",
    fixed=DF + '''
    print(df[df["math"] >= 70]["name"].tolist())
    ''',
    explain="条件で行を絞ってから name 列を取り出し、tolist() でリストにする。df.loc[df[\"math\"] >= 70, \"name\"] と1回で書くこともできる。")

add(kind="edit", topic="並べ替え", title="合計点の高い順",
    prompt="math と english の合計を total 列として追加し、total の高い順に名前をリストで表示しよう。",
    code=DF + '''
    print(df)
    ''',
    expected="['Suzuki', 'Takahashi', 'Sato']",
    fixed=DF + '''
    df["total"] = df["math"] + df["english"]
    print(df.sort_values("total", ascending=False)["name"].tolist())
    ''',
    explain="列どうしの足し算は、行ごとにまとめて計算される。sort_values の ascending=False で大きい順になる。")

add(kind="edit", topic="集計", title="部活ごとの人数",
    prompt="部活ごとの人数を辞書で {'art': 2, 'soccer': 3} と表示しよう。",
    code='''
    import pandas as pd
    df = pd.DataFrame({
        "club": ["soccer", "art", "soccer", "art", "soccer"],
        "score": [60, 80, 70, 90, 80],
    })
    print(df)
    ''',
    expected="{'art': 2, 'soccer': 3}",
    fixed='''
    import pandas as pd
    df = pd.DataFrame({
        "club": ["soccer", "art", "soccer", "art", "soccer"],
        "score": [60, 80, 70, 90, 80],
    })
    print(df.groupby("club").size().to_dict())
    ''',
    explain="groupby(...).size() でグループごとの行数が出る。df[\"club\"].value_counts() でも数えられるが、こちらは多い順に並ぶ。")

add(kind="edit", topic="欠損値", title="欠損値を平均で埋める",
    prompt="欠損値を、ほかの値の平均で埋めてリストで表示しよう。",
    code='''
    import pandas as pd
    s = pd.Series([10, None, 30, None])
    print(s.tolist())
    ''',
    expected="[10.0, 20.0, 30.0, 20.0]",
    fixed='''
    import pandas as pd
    s = pd.Series([10, None, 30, None])
    print(s.fillna(s.mean()).tolist())
    ''',
    explain="fillna(値) で欠損値をその値に置きかえる。s.mean() は欠損値を飛ばして計算するので 20.0 になる。")

# ==================== OpenCV ====================
GROUP = "OpenCV"

add(kind="predict", topic="画像の形", title="画像の shape の順番",
    prompt="幅200、高さ100のカラー画像を作った。何が表示される？",
    code='''
    import numpy as np
    img = np.zeros((100, 200, 3), np.uint8)
    print(img.shape)
    ''',
    choices=["(100, 200, 3)", "(200, 100, 3)", "(3, 100, 200)", "(100, 200)"],
    answer=0,
    explain="OpenCV の画像は numpy の配列で、shape は（高さ, 幅, 色の数）の順。行が縦方向（y）なので、高さが先に来る。座標で言うと img[y, x] の順になる。")

add(kind="predict", topic="色の順番", title="(255, 0, 0) は何色？",
    prompt="表示される画像は何色？",
    code='''
    import numpy as np
    import cv2
    img = np.zeros((60, 120, 3), np.uint8)
    img[:] = (255, 0, 0)
    cv2.imshow("img", img)
    ''',
    choices=["青", "赤", "緑", "白"],
    answer=0,
    answerImage=[0, 0, 255],
    explain="OpenCV は色を B, G, R（青・緑・赤）の順に持つ。(255, 0, 0) は青が最大なので青になる。赤にしたいなら (0, 0, 255)。matplotlib など RGB の順で扱うライブラリに渡すときは、cv2.cvtColor(img, cv2.COLOR_BGR2RGB) で並べかえる。")

add(kind="predict", topic="画素の値", title="200 + 100 は？",
    prompt="何が表示される？",
    code='''
    import numpy as np
    import cv2
    a = np.array([[200]], np.uint8)
    b = np.array([[100]], np.uint8)
    print((a + b)[0, 0], cv2.add(a, b)[0, 0])
    ''',
    choices=["44 255", "300 300", "255 255", "44 44"],
    answer=0,
    explain="画素の型 uint8 は 0〜255 しか持てない。numpy の + ではあふれた分が一周して 300 - 256 = 44 になる。cv2.add は 255 で頭打ちにする（飽和演算）。画像を明るくするときは cv2.add を使う。")

add(kind="predict", topic="切り抜き", title="切り抜いた画像の形",
    prompt="何が表示される？",
    code='''
    import numpy as np
    img = np.zeros((300, 400, 3), np.uint8)
    crop = img[50:150, 100:300]
    print(crop.shape)
    ''',
    choices=["(100, 200, 3)", "(200, 100, 3)", "(150, 300, 3)", "(50, 100, 3)"],
    answer=0,
    explain="img[y1:y2, x1:x2] の順で切り抜く。縦は 50〜150 で 100、横は 100〜300 で 200 になる。終わりの数は含まない。")

add(kind="predict", topic="グレースケール", title="グレースケールにすると",
    prompt="何が表示される？",
    code='''
    import numpy as np
    import cv2
    img = np.zeros((300, 400, 3), np.uint8)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    print(img.shape, gray.shape)
    ''',
    choices=["(300, 400, 3) (300, 400)", "(300, 400, 3) (300, 400, 1)", "(300, 400, 3) (300, 400, 3)", "(300, 400, 3) (400, 300)"],
    answer=0,
    explain="グレースケールは1画素に明るさ1つだけなので、色の次元がなくなって2次元の配列になる。カラー画像向けの処理にそのまま渡すとエラーになることがある。")

add(kind="predict", topic="大きさを変える", title="resize の引数の順番",
    prompt="何が表示される？",
    code='''
    import numpy as np
    import cv2
    img = np.zeros((300, 400, 3), np.uint8)
    small = cv2.resize(img, (200, 100))
    print(small.shape)
    ''',
    choices=["(100, 200, 3)", "(200, 100, 3)", "(150, 200, 3)", "(300, 400, 3)"],
    answer=0,
    explain="cv2.resize の大きさは（幅, 高さ）の順で渡す。ところが shape は（高さ, 幅）の順で表示されるので、逆に見える。OpenCV でいちばん間違えやすいところの1つ。")

add(kind="predict", topic="二値化", title="しきい値ちょうどの画素",
    prompt="何が表示される？",
    code='''
    import numpy as np
    import cv2
    gray = np.array([[100, 127, 128, 200]], np.uint8)
    ret, th = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    print(ret, th)
    ''',
    choices=["127.0 [[  0   0 255 255]]", "127.0 [[  0 255 255 255]]", "[[  0   0 255 255]] 127.0", "127 [[0 0 1 1]]"],
    answer=0,
    explain="THRESH_BINARY は「しきい値より大きい」画素を 255、それ以外を 0 にする。127 ちょうどは 0 になる。cv2.threshold は（使ったしきい値, 結果の画像）の2つを返すので、ret, th のように2つで受け取る。")

add(kind="bug", topic="色の順番", title="赤くしたいのに",
    prompt="画像を赤一色にしたいのに、別の色になる。おかしいのは何行目？",
    code='''
    import numpy as np
    import cv2
    img = np.zeros((60, 120, 3), np.uint8)
    img[:] = (255, 0, 0)
    cv2.imshow("red", img)
    ''',
    answer=[4],
    fixed='''
    import numpy as np
    import cv2
    img = np.zeros((60, 120, 3), np.uint8)
    img[:] = (0, 0, 255)
    cv2.imshow("red", img)
    ''',
    explain="OpenCV は B, G, R の順なので、赤は (0, 0, 255)。(255, 0, 0) は青になる。")

add(kind="bug", topic="大きさを変える", title="縦長になってしまう",
    prompt="縦100×横200 に縮めたいのに、shape が (200, 100, 3) になる。おかしいのは何行目？",
    code='''
    import numpy as np
    import cv2
    img = np.zeros((300, 400, 3), np.uint8)
    small = cv2.resize(img, (100, 200))
    print(small.shape)
    ''',
    answer=[4],
    fixed='''
    import numpy as np
    import cv2
    img = np.zeros((300, 400, 3), np.uint8)
    small = cv2.resize(img, (200, 100))
    print(small.shape)
    ''',
    explain="cv2.resize には（幅, 高さ）の順で渡す。shape の（高さ, 幅）とは逆。")

add(kind="bug", topic="画素の値", title="明るくしたら暗くなった",
    prompt="明るさを 100 上げて 255 にしたいのに、44 になる。おかしいのは何行目？",
    code='''
    import numpy as np
    import cv2
    gray = np.full((2, 2), 200, np.uint8)
    bright = gray + 100
    print(bright[0, 0])
    ''',
    answer=[4],
    fixed='''
    import numpy as np
    import cv2
    gray = np.full((2, 2), 200, np.uint8)
    bright = cv2.add(gray, 100)
    print(bright[0, 0])
    ''',
    explain="uint8 の + は 255 を超えると一周する。cv2.add なら 255 で止まる。なお、カラー画像に cv2.add(img, 100) と数を1つだけ渡すと、青だけに足されるので注意。カラーなら cv2.add(img, (100, 100, 100, 0)) と書く。")

add(kind="bug", topic="切り抜き", title="切り抜く場所がずれる",
    prompt="横 100〜300、縦 50〜150 の範囲（shape (100, 200, 3)）を切り抜きたいのに、形が違う。おかしいのは何行目？",
    code='''
    import numpy as np
    img = np.zeros((300, 400, 3), np.uint8)
    crop = img[100:300, 50:150]
    print(crop.shape)
    ''',
    answer=[3],
    fixed='''
    import numpy as np
    img = np.zeros((300, 400, 3), np.uint8)
    crop = img[50:150, 100:300]
    print(crop.shape)
    ''',
    explain="配列は img[y, x]（縦, 横）の順。横の範囲を先に書いてしまうと、縦と横が入れかわる。")

add(kind="edit", topic="色の順番", title="赤一色の画像",
    prompt="画像を赤一色にして表示し、左上の画素を print しよう。",
    code='''
    import numpy as np
    import cv2
    img = np.zeros((80, 160, 3), np.uint8)
    cv2.imshow("img", img)
    print(img[0, 0])
    ''',
    expected="[  0   0 255]",
    fixed='''
    import numpy as np
    import cv2
    img = np.zeros((80, 160, 3), np.uint8)
    img[:] = (0, 0, 255)
    cv2.imshow("img", img)
    print(img[0, 0])
    ''',
    explain="img[:] = 色 で全画素に同じ色を入れられる。OpenCV は B, G, R の順なので赤は (0, 0, 255)。")

add(kind="edit", topic="グレースケール", title="写真をグレースケールに",
    prompt="sample.png を読み込んでグレースケールにし、画像を表示して shape を print しよう。",
    code='''
    import cv2
    img = cv2.imread("sample.png")
    cv2.imshow("img", img)
    print(img.shape)
    ''',
    expected="(160, 240)",
    fixed='''
    import cv2
    img = cv2.imread("sample.png")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    cv2.imshow("gray", gray)
    print(gray.shape)
    ''',
    explain="cv2.cvtColor(画像, cv2.COLOR_BGR2GRAY) でグレースケールになる。cv2.imread(\"sample.png\", cv2.IMREAD_GRAYSCALE) と、読み込むときにグレースケールにすることもできる。")

add(kind="edit", topic="二値化", title="明るい画素だけ白に",
    prompt="150 より明るい画素を 255、それ以外を 0 にして表示しよう。cv2.threshold を使う。",
    code='''
    import numpy as np
    import cv2
    gray = np.array([[30, 120, 200],
                     [90, 160, 250]], np.uint8)
    print(gray)
    ''',
    expected="[[  0   0 255]\n [  0 255 255]]",
    fixed='''
    import numpy as np
    import cv2
    gray = np.array([[30, 120, 200],
                     [90, 160, 250]], np.uint8)
    ret, th = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    print(th)
    ''',
    explain="cv2.threshold は2つの値を返すので、ret, th で受け取る。numpy だけなら np.where(gray > 150, 255, 0).astype(np.uint8) でも同じ結果になる。")

add(kind="edit", topic="切り抜き", title="真ん中を切り抜く",
    prompt="sample.png（縦160×横240）の真ん中、縦80×横120 の範囲を切り抜いて表示し、shape を print しよう。",
    code='''
    import cv2
    img = cv2.imread("sample.png")
    cv2.imshow("img", img)
    print(img.shape)
    ''',
    expected="(80, 120, 3)",
    fixed='''
    import cv2
    img = cv2.imread("sample.png")
    h, w = img.shape[:2]
    crop = img[h // 4: h * 3 // 4, w // 4: w * 3 // 4]
    cv2.imshow("crop", crop)
    print(crop.shape)
    ''',
    explain="img.shape[:2] で（高さ, 幅）を受け取り、そこから範囲を計算すると、どんな大きさの画像でも使える。直接 img[40:120, 60:180] と書いても正解。")


if __name__ == "__main__":
    for i, p in enumerate(P, 1):
        p["order"] = i
    prefix = {"基礎": "b", "numpy": "np", "pandas": "pd", "OpenCV": "cv"}
    seen = {}
    for p in P:
        key = (p["group"], p["kind"])
        seen[key] = seen.get(key, 0) + 1
        p["id"] = f"{prefix[p['group']]}-{p['kind']}-{seen[key]:02d}"
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "problems.src.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(P, f, ensure_ascii=False, indent=1)
    print(f"{len(P)}問を書き出しました", {g: sum(1 for p in P if p["group"] == g) for g in ["基礎", "numpy", "pandas", "OpenCV"]})
