"""
自動化薪資系統 - 配置檔案
集中管理系統參數、薪資計算規則、Excel結構定義
"""

# ============================================
# 檔案路徑設定
# ============================================
DEFAULT_EXCEL_FILENAME = "薪資系統.xlsx"
EXCEL_OUTPUT_DIR = "./output"

# ============================================
# 工作表名稱定義
# ============================================
SHEET_EMPLOYEES = "員工名單"
SHEET_CASES = "個案記錄"
SHEET_TIMESHEET = "時間表"
SHEET_SALARY_SUMMARY = "薪資總結"

# ============================================
# 員工身份類型
# ============================================
EMPLOYEE_TYPE_FULL_TIME = "正職"
EMPLOYEE_TYPE_PART_TIME = "兼職"
EMPLOYEE_TYPES = [EMPLOYEE_TYPE_FULL_TIME, EMPLOYEE_TYPE_PART_TIME]

# ============================================
# 薪資計算參數（每小時）
# ============================================
# 基本薪資
BASE_HOURLY_RATE = 175  # 底薪 $175/hr

# 地點加給
LOCATION_HOME_RATE = 90  # 到府 +$90/hr
LOCATION_STUDIO_RATE = 70  # 工作室 +$70/hr
LOCATION_TWINS_STUDIO_RATE = 180  # 雙寶工作室 +$180/hr (績效×2)
LOCATION_TWINS_HOME_RATE = 180  # 雙寶到府 +$180/hr (績效×2)

# 津貼
NIGHT_ALLOWANCE = 20  # 夜間津貼 $20/hr (20:00-08:00)
SPECIAL_CARE_ALLOWANCE = 20  # 特照津貼 $20/hr

# 行政與上課
ADMIN_CLASS_RATE = 35  # 行政班/上課 $35/hr

# 加班費倍率
OVERTIME_MULTIPLIER = 1.34  # 加班時薪 × 1.34
OVERTIME_THRESHOLD_HOURS = 12  # 每日超過12小時算加班

# 伙食費
MEAL_ALLOWANCE_SINGLE = 100  # 1餐 $100
MEAL_ALLOWANCE_DOUBLE = 200  # 2餐 $200
MEAL_THRESHOLD_HOURS = 9  # 工作時數 >= 9小時算2餐

# ============================================
# 服務地點類型
# ============================================
LOCATION_HOME = "到府"
LOCATION_STUDIO = "工作室"
LOCATION_TWINS_STUDIO = "雙寶工作室"
LOCATION_TWINS_HOME = "雙寶到府"
LOCATION_ADMIN = "行政班"
LOCATION_CLASS = "上課"

LOCATION_TYPES = [
    LOCATION_HOME,
    LOCATION_STUDIO,
    LOCATION_TWINS_STUDIO,
    LOCATION_TWINS_HOME,
    LOCATION_ADMIN,
    LOCATION_CLASS
]

# ============================================
# 特殊標記
# ============================================
NIGHT_SHIFT_START = 20  # 夜間開始時間 20:00
NIGHT_SHIFT_END = 8  # 夜間結束時間 08:00

# ============================================
# 假別類型
# ============================================
LEAVE_TYPE_OFFICIAL = "公假"
LEAVE_TYPE_ANNUAL = "特休"
LEAVE_TYPE_SICK = "病假"
LEAVE_TYPE_PERSONAL = "事假"

LEAVE_TYPES = [
    LEAVE_TYPE_OFFICIAL,
    LEAVE_TYPE_ANNUAL,
    LEAVE_TYPE_SICK,
    LEAVE_TYPE_PERSONAL
]

# ============================================
# Excel欄位名稱 - 員工名單
# ============================================
COL_EMP_NAME = "員工姓名"
COL_EMP_TYPE = "身份"
COL_EMP_PHONE = "聯絡電話"
COL_EMP_EMAIL = "Email"
COL_EMP_NOTES = "備註"

EMPLOYEE_COLUMNS = [
    COL_EMP_NAME,
    COL_EMP_TYPE,
    COL_EMP_PHONE,
    COL_EMP_EMAIL,
    COL_EMP_NOTES
]

# ============================================
# Excel欄位名稱 - 個案記錄
# ============================================
COL_CASE_ID = "記錄編號"
COL_CASE_DATE = "日期"
COL_CASE_NAME = "個案名稱"
COL_CASE_AGE = "年齡"
COL_CASE_TIME = "服務時間"
COL_CASE_LOCATION_TYPE = "地點類型"
COL_CASE_LOCATION_ADDR = "地點"
COL_CASE_TRANSPORT_FEE = "車馬費"
COL_CASE_EMPLOYEE = "接案人"
COL_CASE_IS_NIGHT = "是否夜間"
COL_CASE_IS_SPECIAL = "是否特照"
COL_CASE_NOTES = "備註"

CASE_COLUMNS = [
    COL_CASE_ID,
    COL_CASE_DATE,
    COL_CASE_NAME,
    COL_CASE_AGE,
    COL_CASE_TIME,
    COL_CASE_LOCATION_TYPE,
    COL_CASE_LOCATION_ADDR,
    COL_CASE_TRANSPORT_FEE,
    COL_CASE_EMPLOYEE,
    COL_CASE_IS_NIGHT,
    COL_CASE_IS_SPECIAL,
    COL_CASE_NOTES
]

# ============================================
# Excel欄位名稱 - 時間表
# ============================================
COL_TIME_EMPLOYEE = "員工姓名"
COL_TIME_MONTH = "月份"
COL_TIME_CASE_HOURS = "個案時數"
COL_TIME_ADMIN_HOURS = "行政時數"
COL_TIME_AVAILABLE_HOURS = "剩餘空班"
COL_TIME_OFFICIAL_LEAVE = "公假時數"
COL_TIME_ANNUAL_LEAVE = "特休時數"
COL_TIME_SICK_LEAVE = "病假時數"
COL_TIME_PERSONAL_LEAVE = "事假時數"

TIMESHEET_COLUMNS = [
    COL_TIME_EMPLOYEE,
    COL_TIME_MONTH,
    COL_TIME_CASE_HOURS,
    COL_TIME_ADMIN_HOURS,
    COL_TIME_AVAILABLE_HOURS,
    COL_TIME_OFFICIAL_LEAVE,
    COL_TIME_ANNUAL_LEAVE,
    COL_TIME_SICK_LEAVE,
    COL_TIME_PERSONAL_LEAVE
]

# ============================================
# Excel欄位名稱 - 薪資總結
# ============================================
COL_SAL_EMPLOYEE = "員工姓名"
COL_SAL_TYPE = "身份"
COL_SAL_MONTH = "月份"

# 工作時數相關
COL_SAL_TOTAL_HOURS = "總工作時數"
COL_SAL_NORMAL_HOURS = "正常時數"
COL_SAL_OVERTIME_HOURS = "加班時數"

# 底薪詳細
COL_SAL_BASE_HOURS = "底薪時數"
COL_SAL_BASE_RATE = "底薪單價"
COL_SAL_BASE_PAY = "底薪總額"

# 地點加給詳細
COL_SAL_LOCATION_TYPE = "地點類型"
COL_SAL_LOCATION_HOURS = "地點加給時數"
COL_SAL_LOCATION_RATE = "地點加給單價"
COL_SAL_LOCATION_ALLOWANCE = "地點加給總額"

# 夜間津貼詳細
COL_SAL_NIGHT_HOURS = "夜間時數"
COL_SAL_NIGHT_RATE = "夜間單價"
COL_SAL_NIGHT_ALLOWANCE = "夜間津貼總額"

# 特照津貼詳細
COL_SAL_SPECIAL_HOURS = "特照時數"
COL_SAL_SPECIAL_RATE = "特照單價"
COL_SAL_SPECIAL_ALLOWANCE = "特照津貼總額"

# 加班費詳細
COL_SAL_OVERTIME_AVG_RATE = "加班平均時薪"
COL_SAL_OVERTIME_MULTIPLIER = "加班倍率"
COL_SAL_OVERTIME_PAY = "加班費總額"

# 伙食費詳細
COL_SAL_MEAL_COUNT = "伙食餐數"
COL_SAL_MEAL_ALLOWANCE = "伙食費總額"

# 其他項目
COL_SAL_TRANSPORT_FEE = "車馬費總計"
COL_SAL_ADMIN_HOURS = "行政/上課時數"
COL_SAL_ADMIN_PAY = "行政/上課薪資"
COL_SAL_LEAVE_DEDUCTION = "假別扣款"
COL_SAL_OTHER = "其他"

# 總薪資
COL_SAL_TOTAL = "總薪資"

# 薪資總結欄位列表（完整版，用於Excel）
SALARY_COLUMNS = [
    COL_SAL_EMPLOYEE,
    COL_SAL_TYPE,
    COL_SAL_MONTH,
    COL_SAL_TOTAL_HOURS,
    COL_SAL_NORMAL_HOURS,
    COL_SAL_OVERTIME_HOURS,
    COL_SAL_BASE_HOURS,
    COL_SAL_BASE_RATE,
    COL_SAL_BASE_PAY,
    COL_SAL_LOCATION_TYPE,
    COL_SAL_LOCATION_HOURS,
    COL_SAL_LOCATION_RATE,
    COL_SAL_LOCATION_ALLOWANCE,
    COL_SAL_NIGHT_HOURS,
    COL_SAL_NIGHT_RATE,
    COL_SAL_NIGHT_ALLOWANCE,
    COL_SAL_SPECIAL_HOURS,
    COL_SAL_SPECIAL_RATE,
    COL_SAL_SPECIAL_ALLOWANCE,
    COL_SAL_OVERTIME_AVG_RATE,
    COL_SAL_OVERTIME_MULTIPLIER,
    COL_SAL_OVERTIME_PAY,
    COL_SAL_MEAL_COUNT,
    COL_SAL_MEAL_ALLOWANCE,
    COL_SAL_TRANSPORT_FEE,
    COL_SAL_ADMIN_HOURS,
    COL_SAL_ADMIN_PAY,
    COL_SAL_LEAVE_DEDUCTION,
    COL_SAL_OTHER,
    COL_SAL_TOTAL
]

# 薪資總結欄位列表（簡化版，用於顯示主要資訊）
SALARY_COLUMNS_SUMMARY = [
    COL_SAL_EMPLOYEE,
    COL_SAL_TYPE,
    COL_SAL_MONTH,
    COL_SAL_TOTAL_HOURS,
    COL_SAL_BASE_PAY,
    COL_SAL_LOCATION_ALLOWANCE,
    COL_SAL_NIGHT_ALLOWANCE,
    COL_SAL_SPECIAL_ALLOWANCE,
    COL_SAL_OVERTIME_PAY,
    COL_SAL_MEAL_ALLOWANCE,
    COL_SAL_TRANSPORT_FEE,
    COL_SAL_ADMIN_PAY,
    COL_SAL_TOTAL
]

# ============================================
# 顏色設定 (用於Excel格式化)
# ============================================
COLOR_HEADER_BG = "4472C4"  # 深藍色
COLOR_HEADER_TEXT = "FFFFFF"  # 白色
COLOR_EVEN_ROW = "E7E6E6"  # 淺灰色
COLOR_ODD_ROW = "FFFFFF"  # 白色
