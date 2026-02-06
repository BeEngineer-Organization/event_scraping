import time
import random
import requests
from bs4 import BeautifulSoup

# undetected_chromedriver のインポート
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- 設定: URLを変更しました ---
# BBCニュース: 国際（World）トピック
NEWS_URL = "https://www.bbc.com/japanese/topics/cyx5k201n3qt"
AI_URL = "https://chatgpt.com/"

def get_reliable_news():
    """ 指定されたトピックページから最新の記事を取得 """
    print(f"[{NEWS_URL}] からニュース一覧を取得中...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        # 1. トピックページの取得
        res = requests.get(NEWS_URL, headers=headers)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')

        top_link = None
        main_tag = soup.find('main')
        
        if main_tag:
             # ページ内のすべてのリンクを取得
             links = main_tag.find_all('a', href=True)
             
             for link in links:
                 href = link['href']
                 # 記事詳細ページへのリンク（/japanese/articles/を含む）かつ、
                 # トピックページ自体のリンクではないものを探す
                 if '/japanese/articles/' in href:
                     # 見つかった最初のリンクを「トップニュース」として採用
                     top_link = link
                     break
        
        if top_link:
            title = top_link.get_text(strip=True)
            relative_link = top_link['href']
            
            # URLの正規化（相対パスなら絶対パスへ）
            article_url = relative_link if relative_link.startswith("http") else f"https://www.bbc.com{relative_link}"
            
            print(f"\n=== 取得したニュース ===\nタイトル: {title}\nURL: {article_url}\n")
            
            # 2. 記事詳細ページの取得（ここは以前と同じ）
            article_res = requests.get(article_url, headers=headers)
            article_soup = BeautifulSoup(article_res.text, 'html.parser')
            main_content = article_soup.find('main')
            
            if main_content:
                paragraphs = main_content.find_all('p')
                # 本文抽出（短いキャプションなどを除外）
                article_text = "\n".join([p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 20])
            else:
                article_text = "本文なし"

            return f"記事タイトル: {title}\nURL: {article_url}\n\n記事本文:\n{article_text[:2000]}"
        else:
            print("ニュース記事のリンクが見つかりませんでした。")
            return None

    except Exception as e:
        print(f"ニュース取得エラー: {e}")
        return None

def automate_chatgpt_undetected(news_content):
    """ ChatGPT自動化処理（変更なし） """
    if not news_content:
        return

    print("Bot検知回避モードでブラウザを起動中...")
    
    options = uc.ChromeOptions()
    
    try:
        # ※ Chromeのバージョンエラーが出る場合は、ここの数値を変更するか削除してください
        driver = uc.Chrome(options=options, version_main=144)
    except Exception as e:
        print(f"ドライバ起動エラー: {e}")
        print("Chromeのバージョンを確認し、コード内の version_main を修正してください。")
        return

    try:
        print(f"\nブラウザで {AI_URL} を開きます...")
        driver.get(AI_URL)

        # ページ読み込み待機
        time.sleep(random.uniform(3, 5))

        wait = WebDriverWait(driver, 20)
        print("入力欄を探しています...")

        try:
            input_box = wait.until(EC.presence_of_element_located((By.ID, "prompt-textarea")))
        except:
            input_box = driver.find_element(By.TAG_NAME, "textarea")

        prompt = f"""
以下のニュース記事を読み、内容を3点の箇条書きで要約してください。
また、この記事の重要なポイントを1行でまとめてください。

{news_content}
        """

        # 1行ずつ入力 + Shift+Enter
        lines = prompt.split('\n')
        for i, line in enumerate(lines):
            input_box.send_keys(line)
            time.sleep(random.uniform(0.01, 0.05)) 
            
            if i < len(lines) - 1:
                input_box.send_keys(Keys.SHIFT, Keys.ENTER)
        
        print("入力完了。少し待機してから送信します。")
        time.sleep(1.5)

        # 送信ボタンクリック処理
        try:
            send_button = driver.find_element(By.CSS_SELECTOR, 'button[data-testid="send-button"]')
            if send_button.is_enabled():
                send_button.click()
                print("送信ボタンをクリックしました。")
            else:
                print("ボタン無効。Enterキーを使用します。")
                input_box.send_keys(Keys.ENTER)
        except:
            print("ボタン見つからず。Enterキーを使用します。")
            input_box.send_keys(Keys.ENTER)

        print("\n--------------------------------------------------")
        print("要約リクエストを送信しました。")
        print("--------------------------------------------------")
        
        input("終了するには Enter を押してください...")

    except Exception as e:
        print(f"Selenium操作エラー: {e}")
    finally:
        pass

def main():
    news_data = get_reliable_news()
    if news_data:
        automate_chatgpt_undetected(news_data)

if __name__ == "__main__":
    main()