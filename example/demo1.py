import time
import random
import requests
from bs4 import BeautifulSoup

# 標準のseleniumではなく、undetected_chromedriver をインポート
import undetected_chromedriver as uc
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- 設定 ---
NEWS_URL = "https://www.bbc.com/japanese"
AI_URL = "https://chatgpt.com/"

def get_reliable_news():
    """ BBCニュースからトップ記事を取得 (ここは変更なし) """
    print(f"[{NEWS_URL}] からニュースを取得中...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        res = requests.get(NEWS_URL, headers=headers)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')

        top_link = None
        main_tag = soup.find('main')
        if main_tag:
            links = main_tag.find_all('a', href=True)
            for link in links:
                if '/japanese/articles/' in link['href']:
                    top_link = link
                    break
        
        if top_link:
            title = top_link.get_text(strip=True)
            relative_link = top_link['href']
            article_url = relative_link if relative_link.startswith("http") else f"https://www.bbc.com{relative_link}"
            
            print(f"\n=== 取得したニュース ===\nタイトル: {title}\nURL: {article_url}\n")
            
            article_res = requests.get(article_url, headers=headers)
            article_soup = BeautifulSoup(article_res.text, 'html.parser')
            main_content = article_soup.find('main')
            
            if main_content:
                paragraphs = main_content.find_all('p')
                article_text = "\n".join([p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 20])
            else:
                article_text = "本文なし"

            return f"記事タイトル: {title}\nURL: {article_url}\n\n記事本文:\n{article_text[:2000]}"
        else:
            print("ニュース記事が見つかりませんでした。")
            return None

    except Exception as e:
        print(f"ニュース取得エラー: {e}")
        return None

def automate_chatgpt_undetected(news_content):
    """ undetected-chromedriver を使用してBot検知を回避する """
    if not news_content:
        return

    print("Bot検知回避モードでブラウザを起動中...")
    
    # undetected-chromedriver の設定
    options = uc.ChromeOptions()
    # options.add_argument("--headless") # デバッグ中はヘッドレスにしない方が良い
    
    # プロファイルエラーを防ぐため、一時的なユーザーデータを使う設定などを自動で行ってくれます
    # Mac/Windows共通で動作します
    try:
        driver = uc.Chrome(options=options,version_main=144)
    except Exception as e:
        print(f"ドライバ起動エラー: {e}")
        print("Chromeが既に起動している場合は、すべて閉じてから再実行してください。")
        return

    try:
        print(f"\nブラウザで {AI_URL} を開きます...")
        driver.get(AI_URL)

        # ページ読み込み待機 (人間らしく少しランダムに待つ)
        time.sleep(random.uniform(3, 5))

        wait = WebDriverWait(driver, 20)
        print("入力欄を探しています...")

        try:
            # 入力欄の特定
            input_box = wait.until(EC.presence_of_element_located((By.ID, "prompt-textarea")))
        except:
            # IDが変わっている場合の保険
            input_box = driver.find_element(By.TAG_NAME, "textarea")

        # プロンプト作成
        prompt = f"""
以下のニュース記事を読み、内容を3点の箇条書きで要約してください。
また、この記事の重要なポイントを1行でまとめてください。

{news_content}
        """

        # --- 人間らしい入力をシミュレート ---
        # 1行ずつ入力 + Shift+Enter
        lines = prompt.split('\n')
        for i, line in enumerate(lines):
            input_box.send_keys(line)
            # 入力速度にゆらぎを持たせる（Bot検知回避に有効）
            time.sleep(random.uniform(0.01, 0.05)) 
            
            if i < len(lines) - 1:
                input_box.send_keys(Keys.SHIFT, Keys.ENTER)
        
        print("入力完了。少し待機してから送信します。")
        time.sleep(1.5)

        # --- 送信処理の強化 ---
        # Enterキーだけでなく、画面上の「送信ボタン」をクリックするロジックを追加
        # これが最も確実な送信方法です。
        try:
            # data-testid="send-button" を持つボタンを探す (ChatGPTの標準的な送信ボタン)
            send_button = driver.find_element(By.CSS_SELECTOR, 'button[data-testid="send-button"]')
            if send_button.is_enabled():
                send_button.click()
                print("送信ボタンをクリックしました。")
            else:
                # ボタンが無効または見つからない場合はEnterキー
                print("送信ボタンが見つからないため、Enterキーを使用します。")
                input_box.send_keys(Keys.ENTER)
        except:
            # エラーならEnterキー
            print("送信ボタン検索に失敗しました。Enterキーを使用します。")
            input_box.send_keys(Keys.ENTER)

        print("\n--------------------------------------------------")
        print("要約リクエストを送信しました。")
        print("スクリプトは終了しますが、ブラウザはそのまま残ります。")
        print("--------------------------------------------------")
        
        # undetected-chromedriverはスクリプト終了時にブラウザを殺す傾向があるため、
        # 無限ループで維持するか、inputで待機させます。
        # ここではユーザーがEnterを押すまでブラウザを維持します。
        input("終了するには Enter を押してください...")

    except Exception as e:
        print(f"Selenium操作エラー: {e}")
    finally:
        # 明示的に閉じたい場合のみコメントアウトを外す
        # driver.quit() 
        pass

def main():
    news_data = get_reliable_news()
    if news_data:
        automate_chatgpt_undetected(news_data)

if __name__ == "__main__":
    main()