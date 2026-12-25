"""野村信託銀行の合言葉認証。"""
# ======================================================
# ライブラリ
# ======================================================
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ======================================================
# 認証前検証
# ======================================================
def validate_secret_answers(answers):
    if not isinstance(answers, dict) or len(answers) != 3:
        raise ValueError("合言葉の対応表には3組全てを設定してください")

    normalized = {}
    for question, answer in answers.items():
        if not isinstance(question, str) or not question.strip():
            raise ValueError("合言葉の対応表に空または不正な質問があります")
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("合言葉の対応表に空または不正な合言葉があります")
        question = question.strip()
        if question in normalized:
            raise ValueError("合言葉の対応表に重複する質問があります")
        normalized[question] = answer
    return normalized

# ======================================================
# 合言葉認証
# ======================================================
def authenticate_secret_answer(driver, answers, question_xpath, wait_time):
    try:
        question = WebDriverWait(driver, wait_time).until(
            lambda d: d.find_element(By.XPATH, question_xpath).text.strip() or False)
        if question not in answers:
            raise ValueError(f"表示された質問に対応する合言葉が設定されていません: {question}")
        else:
            print(f"合言葉認証の質問: {question}")

        answer_input = WebDriverWait(driver, wait_time).until(
            EC.element_to_be_clickable((By.NAME, "MASK_WA_WCH_WD3")))
        answer_input.clear()
        print(f"合言葉認証の回答: {answers[question]}")
        answer_input.send_keys(answers[question])

        next_btn = WebDriverWait(driver, wait_time).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "btnMain1M")))
        next_btn.click()
        WebDriverWait(driver, wait_time).until(EC.staleness_of(answer_input))
        WebDriverWait(driver, wait_time).until(
            EC.invisibility_of_element_located((By.NAME, "MASK_WA_WCH_WD3")))
        next_screen_btn = WebDriverWait(driver, wait_time).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "btnMain1M")))
        next_screen_btn.click()
    except WebDriverException:
        raise RuntimeError("合言葉認証の画面操作または次画面への遷移に失敗しました") from None
