# dai title seo fix5 20261227: explicit rakuten titles for fallback leftovers,
# based on each article's real product data (checked in dai Chrome / logs).
import os, time
import dai_title_seo_fix2_20261227 as fix2

TITLES = {
 '202612270027': '狭い部屋の在宅ワークに！組立不要で安全ロック付き木目調折りたたみローテーブル',
 '202612270024': '羽毛と綿100%の毛布、化繊のチクチクや静電気が気になる人の寝具',
 '202612270023': '自宅で揚げたて串カツを楽しむ卓上フライヤー、1.2Lでサクサク揚げ物',
 '202612270020': 'ふるさと納税の訳ありホタテ玉冷、生食用で刺身やバター焼きに使える大容量',
 '202612270018': '本場博多のもつ鍋セット、自宅で名店の旨味を楽しむ鍋の具材',
 '202612270017': '家族分の布団を温める布団乾燥機、冬の寝具ケアを一度に進める',
 '202612270016': 'デスクワークの足元冷え対策、真冬の足元を温めるフットヒーター',
 '202612270015': '狭いリビングで足を伸ばす、2サイズから選べる70cmローテーブル',
 '202612270010': '布団のような暖かさの着る毛布ルームウェア、軽いもこもこ素材で冬の部屋着',
 '202612270007': 'ソファやベッド横に置けるコの字型サイドテーブル、キャスター付きで移動も楽',
 '202612270005': 'パリ修行シェフの生チョコケーキ、濃厚な味わいを楽しむスイーツ',
 '202612270001': '黒毛和牛オリーブ牛切り落とし1.5kg、自宅の食卓で料亭の味を楽しむ',
 '202612270000': '子供のいるリビングに角丸折りたたみテーブル、木目調で安全に使える',
 '202612260030': '年末の食卓に炊きたてごはん、家族で囲む炊飯器の選び方と容量',
 '202612260028': '揚げ物の後片付けを減らすノンフライヤー6.3L、油なしでサクサク調理',
 '202612260023': '解凍して食べるずわいがにポーション、料亭の甘みを自宅で楽しむ海鮮',
 '202612260018': 'デスクワークや読書中の冷え対策、温度調節できる電気ブランケット',
 '202612260017': '自宅でサクサク串揚げを楽しむ卓上フライヤー、揚げ物パーティーの一台',
 '202612260016': '閉め切った冬の部屋の空気対策、乾燥とよどみを整える空気清浄機',
 '202612260015': '足元の冷え対策にフットウォーマー、デスク下で使う暖房の選び方',
 '202612260010': '車内の砂ぼこりや座席の隙間に、ハンディクリーナーでサッと掃除',
 '202612260007': 'ふるさと納税の黒毛和牛切り落とし定期便、自宅すき焼きを楽しむ3ヶ月',
 '202612260004': '抹茶小豆バスクチーズケーキ12cm、濃厚チーズと抹茶のほろ苦さ',
 '202612260003': '遠赤外線カーボンヒーター、毎日の暖房負担を軽くする3段切替',
 '202612260000': 'デスクワークや読書中の冷え対策、厚手で温度調節できる電気毛布',
}

from rakuten_blog_api import RakutenBlogAPI
api = RakutenBlogAPI(os.environ.get('RAKUTEN_BLOG_ID', 'jack5555'), os.environ.get('RAKUTEN_BLOG_SESSION_B64', ''))
session_file = api._prepare_session_file()
if not session_file:
    raise SystemExit('rakuten session failed')
from playwright.sync_api import sync_playwright
fixed = 0
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
    context = browser.new_context(storage_state=session_file, viewport={'width': 1400, 'height': 1000})
    page = context.new_page()
    for did, new in TITLES.items():
        entry = {'id': did}
        fix2.rakuten_page(page, entry)
        ti = fix2.title_input(page)
        if not ti:
            print('EDIT NG no title input', did); continue
        old = ti.input_value()
        if old == new:
            print('SKIP same', did, new); continue
        ti.fill(new)
        clicked = False
        for sel in ['button#diary_write_public_submit', 'button:text-is("公開する")', 'button:text-is("更新する")', 'input[type="submit"][value="投稿する"]', 'button:has-text("投稿")']:
            try:
                loc = page.locator(sel).first
                if loc.count() and loc.is_visible():
                    loc.click(); clicked = True; break
            except Exception:
                pass
        if not clicked:
            print('EDIT NG no submit', did); continue
        page.wait_for_timeout(3500)
        try:
            modal = page.locator("button:has-text('OK')").first
            if modal.count() and modal.is_visible():
                modal.click(); page.wait_for_timeout(2500)
        except Exception:
            pass
        fix2.rakuten_page(page, entry)
        ti = fix2.title_input(page)
        now = ti.input_value() if ti else ''
        ok = (now == new)
        print('EDIT', 'OK' if ok else 'NG', old, '=>', new, 'https://plaza.rakuten.co.jp/jack5555/diary/%s/' % did)
        if ok: fixed += 1
        time.sleep(1)
    browser.close()
print('RESULT rakuten explicit fixed=%d' % fixed)
