"""
自動化薪資系統 - 工具函式庫
提供通用輔助函式，包含日期處理、數據驗證、Excel操作等
"""

from datetime import datetime, time
from typing import Optional, List, Tuple
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import config


def validate_employee_type(emp_type: str) -> bool:
    """
    驗證員工身份類型是否有效
    
    Args:
        emp_type: 員工身份（正職/兼職）
    
    Returns:
        bool: 是否為有效的員工身份
    """
    return emp_type in config.EMPLOYEE_TYPES


def validate_location_type(location_type: str) -> bool:
    """
    驗證服務地點類型是否有效
    
    Args:
        location_type: 服務地點類型
    
    Returns:
        bool: 是否為有效的地點類型
    """
    return location_type in config.LOCATION_TYPES


def validate_leave_type(leave_type: str) -> bool:
    """
    驗證假別類型是否有效
    
    Args:
        leave_type: 假別類型
    
    Returns:
        bool: 是否為有效的假別
    """
    return leave_type in config.LEAVE_TYPES


def is_night_shift(start_time: time, end_time: time) -> bool:
    """
    判斷工作時間是否包含夜間時段 (20:00-08:00)
    
    Args:
        start_time: 開始時間
        end_time: 結束時間
    
    Returns:
        bool: 是否為夜間班
    """
    night_start = time(config.NIGHT_SHIFT_START, 0)
    night_end = time(config.NIGHT_SHIFT_END, 0)
    
    # 如果開始時間在20:00之後，或結束時間在08:00之前，視為夜間班
    if start_time >= night_start or end_time <= night_end:
        return True
    
    return False


def calculate_night_hours(start_time: str, end_time: str) -> float:
    """
    計算服務時間中夜間時段的時數（20:00-08:00）
    只計算實際重疊的時數
    
    範例：
        - 18:00-22:00 → 2.0 小時（20:00-22:00）
        - 06:00-10:00 → 2.0 小時（06:00-08:00）
        - 21:00-03:00 → 6.0 小時（21:00-03:00，跨日）
        - 10:00-18:00 → 0.0 小時（無重疊）
        - 20:00-08:00 → 12.0 小時（完整夜間）
    
    Args:
        start_time: 開始時間 (HH:MM 格式)
        end_time: 結束時間 (HH:MM 格式)
    
    Returns:
        float: 夜間時段的工作時數
    """
    try:
        # 解析時間
        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")
        
        # 處理跨日情況
        if end < start:
            end = end.replace(day=end.day + 1)
        
        # 定義夜間時段邊界
        night_start = start.replace(hour=config.NIGHT_SHIFT_START, minute=0, second=0)
        night_end = start.replace(hour=config.NIGHT_SHIFT_END, minute=0, second=0)
        
        # 如果夜間結束時間（08:00）小於夜間開始時間（20:00），表示跨日
        # 需要將 night_end 推到隔天
        if night_end.time() < night_start.time():
            night_end = night_end.replace(day=night_end.day + 1)
        
        # 計算重疊時段
        # 重疊開始時間 = max(服務開始, 夜間開始)
        # 重疊結束時間 = min(服務結束, 夜間結束)
        overlap_start = max(start, night_start)
        overlap_end = min(end, night_end)
        
        # 如果服務時間完全在夜間時段之外，則無重疊
        if overlap_start >= overlap_end:
            # 檢查是否有第二段夜間時段（跨日情況）
            # 例如：服務時間 10:00-18:00 不會重疊
            # 但服務時間 06:00-10:00 會與第二天的 06:00-08:00 重疊
            
            # 如果服務開始時間早於 08:00，檢查是否與當天凌晨的夜間時段重疊
            if start.hour < config.NIGHT_SHIFT_END:
                # 這段服務時間可能與當天凌晨的夜間時段重疊
                early_night_end = start.replace(hour=config.NIGHT_SHIFT_END, minute=0, second=0)
                overlap_start_early = start
                overlap_end_early = min(end, early_night_end)
                
                if overlap_start_early < overlap_end_early:
                    duration = (overlap_end_early - overlap_start_early).total_seconds() / 3600
                    return round(duration, 2)
            
            return 0.0
        
        # 計算重疊時數
        duration = (overlap_end - overlap_start).total_seconds() / 3600
        return round(duration, 2)
        
    except ValueError:
        # 時間格式錯誤，返回 0
        return 0.0


def calculate_hours(start_time: str, end_time: str) -> float:
    """
    計算工作時數（支援跨日計算）
    
    Args:
        start_time: 開始時間 (HH:MM 格式)
        end_time: 結束時間 (HH:MM 格式)
    
    Returns:
        float: 工作時數
    """
    try:
        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")
        
        # 如果結束時間小於開始時間,表示跨日
        if end < start:
            end = end.replace(day=end.day + 1)
        
        duration = end - start
        hours = duration.total_seconds() / 3600
        
        return round(hours, 2)
    except ValueError:
        raise ValueError(f"無效的時間格式: {start_time} 或 {end_time}，請使用 HH:MM 格式")


def parse_time_range(time_str: str) -> Tuple[str, str]:
    """
    解析時間區間字串
    
    Args:
        time_str: 時間區間 (例: "09:00-17:00")
    
    Returns:
        Tuple[str, str]: (開始時間, 結束時間)
    """
    try:
        parts = time_str.split("-")
        if len(parts) != 2:
            raise ValueError("時間格式錯誤")
        
        start_time = parts[0].strip()
        end_time = parts[1].strip()
        
        return start_time, end_time
    except:
        raise ValueError(f"無效的時間區間格式: {time_str}，請使用 HH:MM-HH:MM 格式")


def format_currency(amount: float) -> str:
    """
    格式化金額顯示
    
    Args:
        amount: 金額
    
    Returns:
        str: 格式化後的金額字串 (例: "$1,234")
    """
    return f"${amount:,.0f}"


def apply_header_style(worksheet, row_num: int, num_columns: int):
    """
    套用標題列樣式到工作表
    
    Args:
        worksheet: openpyxl工作表物件
        row_num: 標題列的行號
        num_columns: 欄位數量
    """
    # 設定字體、背景色、對齊
    header_font = Font(bold=True, color=config.COLOR_HEADER_TEXT, size=11)
    header_fill = PatternFill(start_color=config.COLOR_HEADER_BG, 
                              end_color=config.COLOR_HEADER_BG, 
                              fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    # 邊框
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # 套用到所有標題儲存格
    for col in range(1, num_columns + 1):
        cell = worksheet.cell(row=row_num, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border


def apply_alternating_row_colors(worksheet, start_row: int, end_row: int, num_columns: int):
    """
    套用交替行顏色
    
    Args:
        worksheet: openpyxl工作表物件
        start_row: 開始行號
        end_row: 結束行號
        num_columns: 欄位數量
    """
    even_fill = PatternFill(start_color=config.COLOR_EVEN_ROW, 
                            end_color=config.COLOR_EVEN_ROW, 
                            fill_type="solid")
    
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    for row in range(start_row, end_row + 1):
        for col in range(1, num_columns + 1):
            cell = worksheet.cell(row=row, column=col)
            cell.border = thin_border
            
            # 偶數行套用淺灰色背景
            if row % 2 == 0:
                cell.fill = even_fill


def auto_adjust_column_width(worksheet, min_width: int = 12, max_width: int = 50):
    """
    自動調整欄位寬度
    
    Args:
        worksheet: openpyxl工作表物件
        min_width: 最小寬度
        max_width: 最大寬度
    """
    for column in worksheet.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)
        
        for cell in column:
            try:
                if cell.value:
                    # 中文字符寬度調整（中文字較寬）
                    cell_length = len(str(cell.value))
                    # 估算中文字符數量
                    chinese_chars = sum(1 for c in str(cell.value) if '\u4e00' <= c <= '\u9fff')
                    adjusted_length = cell_length + chinese_chars * 0.5
                    
                    if adjusted_length > max_length:
                        max_length = adjusted_length
            except:
                pass
        
        adjusted_width = min(max(max_length + 2, min_width), max_width)
        worksheet.column_dimensions[column_letter].width = adjusted_width


def get_or_create_sheet(workbook, sheet_name: str):
    """
    獲取或建立工作表
    
    Args:
        workbook: openpyxl工作簿物件
        sheet_name: 工作表名稱
    
    Returns:
        worksheet: 工作表物件
    """
    if sheet_name in workbook.sheetnames:
        return workbook[sheet_name]
    else:
        return workbook.create_sheet(sheet_name)


def format_date(date_obj) -> str:
    """
    格式化日期顯示
    
    Args:
        date_obj: datetime物件或日期字串
    
    Returns:
        str: 格式化的日期字串 (YYYY-MM-DD)
    """
    if isinstance(date_obj, datetime):
        return date_obj.strftime("%Y-%m-%d")
    elif isinstance(date_obj, str):
        return date_obj
    else:
        return str(date_obj)


def safe_float(value, default: float = 0.0) -> float:
    """
    安全地轉換為浮點數
    
    Args:
        value: 要轉換的值
        default: 預設值
    
    Returns:
        float: 轉換後的浮點數
    """
    try:
        return float(value) if value else default
    except (ValueError, TypeError):
        return default


def safe_int(value, default: int = 0) -> int:
    """
    安全地轉換為整數
    
    Args:
        value: 要轉換的值
        default: 預設值
    
    Returns:
        int: 轉換後的整數
    """
    try:
        return int(value) if value else default
    except (ValueError, TypeError):
        return default
