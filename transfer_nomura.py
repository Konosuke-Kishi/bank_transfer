# ======================================================
# ライブラリ
# ======================================================
from config import CONFIG
from config_nomura import CONFIG as NOMURA_CONFIG
from notify import line_notify
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pyotp, chromedriver_autoinstaller, geckodriver_autoinstaller
import time

# ======================================================
# 設定ファイル（config.py）の読み込み
# ======================================================
# 使用するブラウザの種類
USE_BROWSER = NOMURA_CONFIG['useBrowser']
# 入金金額
AMOUNT_OF_MONEY = CONFIG["amountOfMoney"]
# ヘッドレスブラウザを使用するかどうか
USE_HEADLESS_BROWSER = CONFIG['useHeadlessBrowser']
# 待機時間
ELEMENT_WAIT_TIME = NOMURA_CONFIG["elementWaitTime"]
DEVICE_AUTH_WAIT_TIME = NOMURA_CONFIG["deviceAuthWaitTime"]
# Chromeユーザプロファイルの格納先パス
CHROME_USER_DATA_DIR = CONFIG['chromeUserDataDir']
# Firefoxユーザプロファイルの格納先パス
FIREFOX_USER_DATA_DIR = CONFIG['firefoxUserDataDir']
# ウィンドウ設定
WINDOW_WIDTH = CONFIG['windowWidth']
WINDOW_HEIGHT = CONFIG['windowHeight']
# 野村信託銀行情報
NOMURA_BANK_PHONE1 = NOMURA_CONFIG["nomurabankPhone1"]
NOMURA_BANK_PHONE2 = NOMURA_CONFIG["nomurabankPhone2"]
NOMURA_BANK_PHONE3 = NOMURA_CONFIG["nomurabankPhone3"]
NOMURA_BANK_LOGIN_URL = NOMURA_CONFIG["nomurabankLoginUrl"]
NOMURA_SEC_OTP_SECRET = NOMURA_CONFIG["nomurasecOTPSecret"]
NOMURA_BANK_OTP_SECRET = NOMURA_CONFIG["nomurabankOTPSecret"]
NOMURA_BANK_BRANCH_CODE = NOMURA_CONFIG["nomurabankBranchCode"]
NOMURA_BANK_ACCOUNT_NUM = NOMURA_CONFIG["nomurabankAccountNum"]
NOMURA_BANK_PAYMENT_COUNT = NOMURA_CONFIG["nomurabankPaymentCount"]
NOMURA_BANK_QUESTION_XPATH = NOMURA_CONFIG["nomurabankQuestionXPath"]
NOMURA_BANK_PHONE_NUMBER_XPATH = NOMURA_CONFIG["nomurabankPhoneNumberXPath"]

# ======================================================
# ドライバの設定
# ======================================================
def create_driver():
  if(USE_BROWSER == "Firefox"):
    executable_path = geckodriver_autoinstaller.install()
    options = webdriver.FirefoxOptions()
    options.add_argument('--disable-popup-blocking')
    options.headless = USE_HEADLESS_BROWSER
    service = webdriver.firefox.service.Service(executable_path)
    return webdriver.Firefox(service=service, options=options)
  if(USE_BROWSER == "Chrome"):
    executable_path = chromedriver_autoinstaller.install()
    options = webdriver.ChromeOptions()
    options.add_argument('--disable-popup-blocking')
    options.headless = USE_HEADLESS_BROWSER
    service = webdriver.chrome.service.Service(executable_path)
    return webdriver.Chrome(service=service, options=options)

# ======================================================
# メイン処理
# ======================================================
def nomura_trust_bank_transfer():
    # driverの設定
    driver = create_driver()
    try:
        # ログイン画面へアクセス
        print("ログイン画面へアクセス中...")
        driver.get(NOMURA_BANK_LOGIN_URL)
        
        # ウィンドウサイズ設定
        driver.set_window_size(WINDOW_WIDTH, WINDOW_HEIGHT)

        # =====================================================================================================================
        # TODO パスキーログイン処理　PoC実施中
        # =====================================================================================================================

        time.sleep(DEVICE_AUTH_WAIT_TIME)
        
        # ワンタイムパスワード入力
        print("ワンタイムパスワード入力...")
        sec_otp_input = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
            EC.element_to_be_clickable((By.ID, "passwd1")))
        sec_otp_input.clear()
        sec_otp_input.send_keys(pyotp.TOTP(NOMURA_SEC_OTP_SECRET).now())

        # 認証ボタン押下
        print("認証ボタン押下...")
        auth_btn = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
            EC.element_to_be_clickable((By.NAME, "_ActionID")))
        auth_btn.click()

        # 質問内容取得
        # print("質問内容取得...")
        # auth_secret_question = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
        #     EC.presence_of_element_located((By.XPATH, NOMURA_BANK_QUESTION_XPATH)))
        # auth_secret_question = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
        #     lambda d: d.find_element(By.XPATH, NOMURA_BANK_QUESTION_XPATH).text.strip() or False)
        # WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
        #     EC.text_to_be_present_in_element((By.XPATH, NOMURA_BANK_QUESTION_XPATH), auth_secret_question))

        # ===================================================================================================================
        # TODO 合言葉認証処理　事前に用意した質問と合言葉の対応表から合言葉を取得する
        # ===================================================================================================================

        # 合言葉入力
        # print("合言葉入力...")
        # secret_answer_input = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
        #     EC.presence_of_element_located((By.NAME, "MASK_WA_WCH_WD3")))
        # secret_answer_input.clear()
        # secret_answer_input.send_keys()

        time.sleep(DEVICE_AUTH_WAIT_TIME)

        # 次へボタン押下
        print("次へボタン押下...")
        next_btn = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "btnMain1M")))
        next_btn.click()       

        # 次の画面へボタン押下
        print("次の画面へボタン押下...")
        next_screen_btn = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "btnMain1M")))
        next_screen_btn.click()

        # 振込メニューへ
        transfer_link = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
            EC.element_to_be_clickable((By.LINK_TEXT, "振込")))
        transfer_link.click()

        # 振込ループ処理
        for i in range(NOMURA_BANK_PAYMENT_COUNT):
            print(f"振込処理 {i+1} / {NOMURA_BANK_PAYMENT_COUNT} 回目開始")

            # 振込先選択 (「選択」リンク)
            print("振込先を選択...")
            select_payee_link = WebDriverWait(driver, DEVICE_AUTH_WAIT_TIME).until(
                EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "選")))
            select_payee_link.click()

            # 電話番号入力
            print("電話番号入力...")
            tel1_input = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.presence_of_element_located((By.NAME, "CMCTN_DEST_TEL_NUM1")))
            tel1_input.clear()
            tel1_input.send_keys(NOMURA_BANK_PHONE1)
                
            tel2_input = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.presence_of_element_located((By.NAME, "CMCTN_DEST_TEL_NUM2")))
            tel2_input.clear()
            tel2_input.send_keys(NOMURA_BANK_PHONE2)
                
            tel3_input = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.presence_of_element_located((By.NAME, "CMCTN_DEST_TEL_NUM3")))
            tel3_input.clear()
            tel3_input.send_keys(NOMURA_BANK_PHONE3)

            # 金額入力
            print(f"金額入力: {AMOUNT_OF_MONEY}円")
            amount_input = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.presence_of_element_located((By.NAME, "PIA_AMT_INPUT")))
            amount_input.clear()
            amount_input.send_keys(AMOUNT_OF_MONEY)

            # 確認へ
            print("確認画面へ...")
            confirm_btn = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.element_to_be_clickable((By.NAME, "ACT_doConfirm")))
            confirm_btn.click()

            # 架電する電話番号を選択
            print("架電する電話番号を選択...")
            tel_checkbox = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.element_to_be_clickable((By.XPATH, NOMURA_BANK_PHONE_NUMBER_XPATH)))
            tel_checkbox.send_keys(Keys.SPACE)

            # 電話をかけて認証ボタンを押下
            print("電話をかけて認証ボタンを押下...")
            confirm_btn = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "電話をかけて認証")))
            confirm_btn.click()

            # 認証用電話番号取得
            print(f"認証用電話番号取得...")
            auth_tel_no = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.presence_of_element_located((By.ID, "AUTHENTIC_NUMBER")))
            auth_tel_text = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                lambda d: d.find_element(By.ID, "AUTHENTIC_NUMBER").text.strip() or False)
            WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.text_to_be_present_in_element((By.ID, "AUTHENTIC_NUMBER"), auth_tel_text))

            # 認証用電話番号をLINEでスマホに通知
            msg = f"認証用電話番号は\n{auth_tel_no.text}"
            line_notify(msg)
            print(f"電話認証完了待機:{DEVICE_AUTH_WAIT_TIME}秒...")

            # ワンタイムパスワード入力
            print("ワンタイムパスワード入力...")
            bank_otp_input = WebDriverWait(driver, DEVICE_AUTH_WAIT_TIME).until(
                EC.element_to_be_clickable((By.NAME, "MASK_INC_SPOTP_PWD")))
            bank_otp_input.clear()
            bank_otp_input.send_keys(pyotp.TOTP(NOMURA_BANK_OTP_SECRET).now())

            # 実行ボタン押下
            print("実行ボタン押下...")
            WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.invisibility_of_element_located((By.ID, "TB_overlay")))
            execute_btn = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
                EC.element_to_be_clickable((By.NAME, "ACT_doDecide")))
            execute_btn.click()

            # 次の振込へ
            next_url_link = WebDriverWait(driver, DEVICE_AUTH_WAIT_TIME).until(
                EC.element_to_be_clickable((By.LINK_TEXT, "続けて振込をする")))
            print(f"振込処理 {i+1} 回目完了")

            # 次の振込へ
            next_url_link.click()

        # ログアウト押下
        print("ログアウト処理...")
        logout_link = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
        EC.element_to_be_clickable((By.LINK_TEXT, "ログアウト")))
        logout_link.click()
        
        # ログアウト実行
        print("ログアウト確認...")
        close_btn = WebDriverWait(driver, ELEMENT_WAIT_TIME).until(
            EC.element_to_be_clickable((By.ID, "button")))
        close_btn.click()
        print("ログアウトしました。")

    # エラー処理
    except Exception as e:
        print(f"ステータス: エラー - {e}")
        import traceback
        traceback.print_exc()
            
    # ブラウザを終了
    finally:
        print("ブラウザを終了します")
        driver.quit()

if __name__ == "__main__":
    nomura_trust_bank_transfer()
