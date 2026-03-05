from bs4 import BeautifulSoup

import urllib.request as req

from urllib.parse import urljoin

import time



def get_match_detail(target_url):

    try:

        res = req.urlopen(target_url)

        soup = BeautifulSoup(res, "html.parser")

    except Exception as e:

        print(f"URLアクセスエラー: {e}")

        return None



    # 最終的な格納先

    all_list = []

    list_A = []

    list_B = []



    # --- 1. チーム名の取得 ---

    team_name_a = "Team A"

    team_name_b = "Team B"



    score_area = soup.select_one("div#score-area")

    if not score_area:

        # バックアップ

        score_rows = soup.select("div.score-rows")

        if score_rows:

            score_area = score_rows[0]



    if score_area:

        # Team A

        el_a = score_area.select_one("div.left-middle div.team-name div.j_name a")

        if el_a:

            team_name_a = el_a.string.strip()

        else:

            el_a_span = score_area.select_one("div.left-middle div.team-name div.j_name")

            if el_a_span: team_name_a = el_a_span.get_text(strip=True)



        # Team B

        el_b = score_area.select_one("div.right-middle div.team-name div.j_name a")

        if el_b:

            team_name_b = el_b.string.strip()

        else:

            el_b_span = score_area.select_one("div.right-middle div.team-name div.j_name")

            if el_b_span: team_name_b = el_b_span.get_text(strip=True)



    list_A.append(team_name_a)

    list_B.append(team_name_b)



    # --- 2. 監督 (Manager) ---

    # Team A

    teamAkantoku = soup.select("div.team-a-out")

    num_a = 3 if len(teamAkantoku) == 4 else 2

    l = []

    if len(teamAkantoku) > num_a:

        manager_element = teamAkantoku[num_a].select_one("div.member-list > a")

        if manager_element: l.append(manager_element.string)

    list_A.append(l)



    # Team B

    teamBkantoku = soup.select("div.team-b-out")

    l = []

    for block in teamBkantoku:

        manager_element = block.select_one("div.member-list > a")

        if manager_element:

            l.append(manager_element.string)

            break

    list_B.append(l)



    # --- 3. スタメンと交代 ---

    # Team A

    teamA_out = soup.select("div.team-a-out")

    num_a = 1 if len(teamA_out) == 4 else 0

    l_start, c_sub = [], []

    

    if len(teamA_out) > num_a:

        dvi_team_a = teamA_out[num_a].select("div.team-a")

        for dvi in dvi_team_a:

            player_elem = dvi.select_one("span.pc > a")

            member_change = dvi.select_one("span.member-change > span.pc > a")

            member_change_minute = dvi.select_one("span.member-change")

            

            if player_elem:

                starter_name = player_elem.string

                l_start.append(starter_name)

                if member_change and member_change_minute:

                    sub_name = member_change.string

                    s = member_change_minute.get_text()

                    first, second = s.find('('), s.find('分')

                    if first != -1 and second != -1:

                        minute = s[first+1 : second+1].strip()

                        c_sub.append([starter_name, sub_name, minute])

            if len(l_start) == 11: break

    list_A.append(l_start)

    list_A.append(c_sub)



    # Team B

    teamB_out = soup.select("div.team-b-out")

    num_b = 1 if len(teamB_out) == 4 else 0

    l_start, c_sub = [], []



    if len(teamB_out) > num_b:

        dvi_team_b = teamB_out[num_b].select("div.team-a")

        for dvi in dvi_team_b:

            player_elem = dvi.select_one("span.pc > a")

            member_change = dvi.select_one("span.member-change > span.pc > a")

            member_change_minute = dvi.select_one("span.member-change")

            

            if player_elem:

                starter_name = player_elem.string

                l_start.append(starter_name)

                if member_change and member_change_minute:

                    sub_name = member_change.string

                    s = member_change_minute.get_text()

                    first, second = s.find('('), s.find('分')

                    if first != -1 and second != -1:

                        minute = s[first+1 : second+1].strip()

                        c_sub.append([starter_name, sub_name, minute])

            if len(l_start) == 11: break

    list_B.append(l_start)

    list_B.append(c_sub)



    # --- 4. 得点情報 ---

    score_rows = soup.select("div.score-rows")

    if len(score_rows) > 1:

        score = score_rows[1]

        scoreA = score.select_one("div.left-middle")

        scoreB = score.select_one("div.right-middle")



        # A Goals

        l = []

        if scoreA:

            for item in scoreA.select("span.pc"):

                elem = item.select_one("a")

                if elem:

                    name = elem.string

                    s = str(item)

                    first, second = s.find('('), s.find(')')

                    minute = s[first+1 : second-1] if (first!=-1 and second!=-1) else ""

                    if (name, minute) not in l: l.append((name, minute))

        list_A.append(l)



        # B Goals

        l = []

        if scoreB:

            for item in scoreB.select("span.pc"):

                elem = item.select_one("a")

                if elem:

                    name = elem.string

                    s = str(item)

                    first, second = s.find('('), s.find(')')

                    minute = s[first+1 : second-1] if (first!=-1 and second!=-1) else ""

                    if (name, minute) not in l: l.append((name, minute))

        list_B.append(l)

    else:

        list_A.append([])

        list_B.append([])



    # --- 5. カード情報 ---

    yellow_A, red_A = [], []

    yellow_B, red_B = [], []

    

    if len(score_rows) > 2:

        card = score_rows[2]

        cardA = card.select_one("div.left-middle")

        cardB = card.select_one("div.right-middle")



        def extract_cards(card_block, y_list, r_list):

            if not card_block: return

            items = card_block.select("img, span.pc")

            ctype = ""

            for item in items:

                if item.name == "img":

                    ctype = "YC" if "YC" in item.get("src", "") else "RC"

                elif item.name == "span":

                    elem_a = item.select_one("a")

                    if elem_a:

                        name = elem_a.string

                        s = item.get_text()

                        first, second = s.find('('), s.find(')')

                        minute = s[first+1 : second-1] if (first!=-1 and second!=-1) else ""

                        data = (name, minute)

                        if ctype == "YC":

                            if data not in y_list: y_list.append(data)

                        else:

                            if data not in r_list: r_list.append(data)



        extract_cards(cardA, yellow_A, red_A)

        extract_cards(cardB, yellow_B, red_B)



    list_A.extend([yellow_A, red_A])

    list_B.extend([yellow_B, red_B])



    all_list.append(list_A)

    all_list.append(list_B)

    return all_list





# メイン処理: リスト取得 -> 各試合ループ



# 1. 試合一覧ページからURLを取得

list_url = "https://web.gekisaka.jp/livescore/list/?season=24922"

base_url = "https://web.gekisaka.jp"



print(f"試合一覧を取得中: {list_url}")

try:

    res = req.urlopen(list_url)

    soup = BeautifulSoup(res, "html.parser")

    

    match_urls = []

    content_area = soup.find("div", id="geki_contentitem_0")

    

    if content_area:

        links = content_area.find_all("a")

        for link in links:

            href = link.get("href")

            if href and "livescore/detail?match=" in href:

                full_url = urljoin(base_url, href)

                # 重複なしで追加

                if full_url not in match_urls:

                    match_urls.append(full_url)

    

    print(f"合計 {len(match_urls)} 試合のリンクが見つかりました。\n")



except Exception as e:

    print(f"一覧取得エラー: {e}")

    match_urls = []



# 2. 各試合URLをループして詳細データを取得

all_matches_data = []



for i, url in enumerate(match_urls):

    print(f"[{i+1}/{len(match_urls)}] データを取得中... : {url}")

    

    # 関数を呼び出し

    match_data = get_match_detail(url)

    

    if match_data:

        team_a_data = match_data[0]

        team_b_data = match_data[1]

        

        # 簡易表示 (進捗確認用)

        print(f"   -> {team_a_data[0]} vs {team_b_data[0]} 取得完了")

        

        # 全データリストに追加

        all_matches_data.append(match_data)

    else:

        print("   -> 取得失敗")



    # サーバー負荷軽減のため1秒待機 (重要)

    time.sleep(1)



print("\n==========================================")

print("全データの取得が完了しました。")

print(f"取得成功数: {len(all_matches_data)}")

# all_matches_data に全てのデータが格納されています
