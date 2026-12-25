"""野村證券の仮想パスキー登録・検証。"""
# ======================================================
# ライブラリ
# ======================================================
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.virtual_authenticator import VirtualAuthenticatorOptions
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.remote.command import Command
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


ROOT = Path(__file__).resolve().parent

# ======================================================
# パスキーのパスを取得する
# ======================================================
def passkey_path(filename):
    path = Path(filename).expanduser()
    return path if path.is_absolute() else ROOT / path

# ======================================================
# Firefox ドライバを作成する
# ======================================================
def create_firefox_driver(headless=False, virtual_prefs=True):
    executable = shutil.which("geckodriver")
    if not executable:
        raise RuntimeError("geckodriver 0.37.0 以上が PATH に必要です。")
    output = subprocess.check_output([executable, "--version"], text=True)
    match = re.search(r"geckodriver\s+(\d+)\.(\d+)\.(\d+)", output)
    if not match or tuple(map(int, match.groups())) < (0, 37, 0):
        raise RuntimeError("geckodriver 0.37.0 以上が必要です。")
    options = webdriver.FirefoxOptions()
    if headless:
        options.add_argument("-headless")
    options.set_capability("webauthn:virtualAuthenticators", True)
    if virtual_prefs:
        options.set_preference("security.webauth.webauthn_enable_softtoken", True)
        options.set_preference("security.webauth.webauthn_enable_usbtoken", False)
        options.set_preference("security.webauthn.enable_macos_passkeys", False)
    return webdriver.Firefox(service=Service(executable_path=executable), options=options)

# ======================================================
# パスキーファイルを読み込む
# ======================================================
def load_passkey(path):
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        raise ValueError("パスキーファイルの JSON が不正です。") from None
    if (not isinstance(data, dict) or data.get("version") != 1
            or not isinstance(data.get("authenticatorOptions"), dict)
            or not isinstance(data.get("credentials"), list)
            or not data["credentials"]
            or not all(isinstance(item, dict) for item in data["credentials"])):
        raise ValueError("パスキーファイルの形式が不正、または Credential が空です。")
    return data


# ======================================================
# パスキーファイルを書き込む
# ======================================================
def write_passkey(path, data):
    path = Path(path)
    fd, temp_path = tempfile.mkstemp(
        prefix=".tmp_nomura_passkey_", suffix="_edit.json", dir=path.parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.replace(temp_path, path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


# ======================================================
# 仮想オーセンティケータを追加する
# ======================================================
def add_authenticator(driver, options):
    result = driver.execute(Command.ADD_VIRTUAL_AUTHENTICATOR, options)
    auth_id = result.get("value")
    if not isinstance(auth_id, str) or not auth_id:
        raise RuntimeError("仮想オーセンティケータの作成に失敗しました。")
    return auth_id


# ======================================================
# 仮想オーセンティケータから Credential を取得する
# ======================================================
def get_credentials(driver, auth_id):
    result = driver.execute(Command.GET_CREDENTIALS, {"authenticatorId": auth_id})
    credentials = result.get("value")
    if not isinstance(credentials, list) or not credentials or not all(
        isinstance(credential, dict) for credential in credentials
    ):
        raise RuntimeError("仮想オーセンティケータから Credential を取得できませんでした。")
    return credentials


# ======================================================
# 仮想オーセンティケータのセットアップ
# ======================================================
def setup_virtual_passkey(driver, path):
    data = load_passkey(path)
    auth_id = add_authenticator(driver, data["authenticatorOptions"])
    for credential in data["credentials"]:
        try:
            driver.execute(Command.ADD_CREDENTIAL, {**credential, "authenticatorId": auth_id})
        except Exception:
            raise RuntimeError("Credential の復元に失敗しました。") from None
    return auth_id, data


# ======================================================
# 仮想オーセンティケータの Credential 更新
# ======================================================
def save_updated_credentials(driver, path, auth_id, data):
    data["credentials"] = get_credentials(driver, auth_id)
    write_passkey(path, data)


# ======================================================
# パスキーログイン
# ======================================================
def login_with_passkey(driver, path, selector, wait_time, login_url, success_path):
    login_host = urlsplit(login_url).hostname
    if not login_host or not success_path.startswith("/"):
        raise ValueError("パスキーログイン URL または認証後のパスが不正です。")
    auth_id, data = setup_virtual_passkey(driver, path)
    driver.get(login_url)
    button = WebDriverWait(driver, wait_time).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
    )
    try:
        button.click()
        WebDriverWait(driver, wait_time).until(
            lambda d: urlsplit(d.current_url).hostname == login_host
            and urlsplit(d.current_url).path == success_path
        )
    finally:
        # 認証後の遷移が失敗しても認証器のカウンターは進み得る。
        save_updated_credentials(driver, path, auth_id, data)


# ======================================================
# パスキー登録
# ======================================================
def register(path, login_url):
    if path.exists():
        raise FileExistsError("パスキーファイルが既に存在するため上書きしません。")
    driver = create_firefox_driver(virtual_prefs=False)
    try:
        driver.get(login_url)
        print("1.既存パスキーでログインしてください。")
        print("2.口座情報/手続き\"サービス・契約情報照会/変更\" に進み、パスキー追加登録ボタンを押してください。")
        print("3.同じ Firefox の 別タブでabout:config を開き、以下の通り変更してください。")
        print("security.webauth.webauthn_enable_softtoken = true")
        print("security.webauth.webauthn_enable_usbtoken = false")
        input("4.設定変更後、登録ボタンを押す前に Enter > ")
        options = VirtualAuthenticatorOptions()
        options.protocol = "ctap2"
        options.transport = "internal"
        options.has_resident_key = True
        options.has_user_verification = True
        options.is_user_verified = True
        options.is_user_consenting = True
        options_dict = options.to_dict()
        auth_id = add_authenticator(driver, options_dict)
        print("5.仮想オーセンティケータを作成しました。登録ボタンを押してください。")
        print("macOS の保存ダイアログが出た場合はキャンセルしてください。")
        input("6.登録完了後に Enter > ")
        credentials = get_credentials(driver, auth_id)
        if path.exists():
            raise FileExistsError("パスキーファイルが既に存在するため上書きしません。")
        write_passkey(path, {
            "version": 1, "authenticatorOptions": options_dict, "credentials": credentials
        })
        for credential in credentials:
            print(f"rpId={credential.get('rpId')}, signCount={credential.get('signCount')}")
        print(f"保存しました: {path}")
    finally:
        driver.quit()

# ======================================================
# メイン処理
# ======================================================
def main():
    from config_nomura import CONFIG as config

    parser = argparse.ArgumentParser(description="野村パスキー登録・ログイン検証")
    parser.add_argument("command", choices=("register", "verify"))
    args = parser.parse_args()
    path = passkey_path(config["nomurasecPasskeyFile"])
    if args.command == "register":
        register(path, config["nomurasecPasskeyLoginUrl"])
        return
    driver = create_firefox_driver()
    try:
        login_with_passkey(driver, path, config["nomurasecPasskeyLoginSelector"],
                           config["elementWaitTime"], config["nomurabankLoginUrl"],
                           config["nomurasecPasskeySuccessPath"])
        print("パスキー認証後のワンタイムパスワード画面に到達しました。")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
