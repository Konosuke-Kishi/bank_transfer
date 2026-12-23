# ======================================================
# 野村信託銀行の設定ファイル
# ======================================================
CONFIG = {
  # 使用するブラウザの種類
  'useBrowser': 'Chrome', # "Chrome" or "Firefox"
  # ページ要素が見つかるまでの待機時間（秒）
  'elementWaitTime': 30,
  # デバイス認証の完了を待機する時間（秒）
  'deviceAuthWaitTime': 120,
  # 野村信託銀行の店番号
  'nomurabankBranchCode': 'xxx',
  # 野村信託銀行の口座番号
  'nomurabankAccountNum': 'xxxxxxxx',
  # 野村信託銀行のログインURL
  'nomurabankLoginUrl': 'https://hometrade.nomura.co.jp/web/rmfCmnEtcExcSso8Action.do',
  # 野村信託銀行の認証用電話番号
  'nomurabankPhone1': 'xxx',
  'nomurabankPhone2': 'xxxx',
  'nomurabankPhone3': 'xxxx',
  # 野村證券のワンタイム認証セットアップキー
  'nomurasecOTPSecret': 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx',
  # 野村信託銀行のワンタイム認証セットアップキー
  'nomurabankOTPSecret': 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx',
  # 野村信託銀行の振込回数
  'nomurabankPaymentCount': 10,
  # 野村信託銀行の質問のXPath
  'nomurabankQuestionXPath': '/html/body/div/div/div/form/table[1]/tbody/tr[1]/td',
  # 野村信託銀行の架電する電話番号のXPath
  'nomurabankPhoneNumberXPath': '/html/body/div[1]/div/div/form[1]/table[3]/tbody/tr/td/table/tbody/tr[2]/td/div/input'
}