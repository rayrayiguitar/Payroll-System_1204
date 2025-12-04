"""
自動化薪資系統 - 個案管理模組
處理員工接案記錄的新增、查詢、統計功能
"""

import openpyxl
from typing import List, Dict, Optional
from datetime import datetime
import config
import utils


class CaseManager:
    """個案管理類別"""
    
    def __init__(self, workbook: openpyxl.Workbook):
        """
        初始化個案管理器
        
        Args:
            workbook: Excel工作簿物件
        """
        self.workbook = workbook
        self.worksheet = utils.get_or_create_sheet(workbook, config.SHEET_CASES)
    
    def add_case(self, date: str, case_name: str, age: int, service_time: str,
                 location_type: str, location_addr: str, transport_fee: float,
                 employee: str, is_special: bool = False, notes: str = "") -> str:
        """
        新增個案記錄
        
        Args:
            date: 日期 (格式: YYYY-MM-DD)
            case_name: 個案名稱
            age: 年齡
            service_time: 服務時間 (格式: HH:MM-HH:MM)
            location_type: 地點類型
            location_addr: 地點地址
            transport_fee: 車馬費
            employee: 接案人姓名
            is_special: 是否特照
            notes: 備註
        
        Returns:
            str: 新增的記錄編號
        """
        # 驗證地點類型
        if not utils.validate_location_type(location_type):
            raise ValueError(f"無效的地點類型: {location_type}")
        
        # 自動計算是否為夜間（根據服務時間是否與 20:00-08:00 重疊）
        is_night = False
        try:
            night_hours = utils.calculate_night_hours(service_time)
            is_night = night_hours > 0  # 有夜間時數即標記為夜間
        except:
            # 解析失敗則預設為否
            is_night = False
        
        ws = utils.get_or_create_sheet(self.workbook, config.SHEET_CASES)
        
        # 如果是新工作表，建立標題列
        if ws.max_row == 1 and ws.cell(1, 1).value is None:
            for idx, col_name in enumerate(config.CASE_COLUMNS, start=1):
                ws.cell(row=1, column=idx, value=col_name)
            utils.apply_header_style(ws, 1, len(config.CASE_COLUMNS))
        
        # 生成記錄編號
        # Note: The original code generated case_id based on next_row.
        # The provided snippet uses self._generate_case_id().
        # Assuming _generate_case_id is defined elsewhere or will be added.
        # For now, we'll use the original logic to ensure functionality.
        next_row = ws.max_row + 1
        case_id = f"C{next_row - 1:05d}"
        
        # 準備資料列
        case_data = [
            case_id,
            date,
            case_name,
            age,
            service_time,
            location_type,
            location_addr,
            transport_fee,
            employee,
            "是" if is_night else "否",
            "是" if is_special else "否",
            notes
        ]
        
        # 寫入資料
        for col_idx, value in enumerate(case_data, start=1):
            ws.cell(row=next_row, column=col_idx, value=value)
        
        # Calculate hours for the print statement, as it was in the original code
        try:
            start_time, end_time = utils.parse_time_range(service_time)
            hours = utils.calculate_hours(start_time, end_time)
        except ValueError:
            hours = 0 # Default if parsing fails
            
        print(f"✅ 成功新增個案：{case_name} - {employee} ({hours}小時) - 編號：{case_id}")
        return case_id
    
    def delete_case(self, case_id: str) -> bool:
        """
        刪除個案記錄
        
        Args:
            case_id: 個案編號
            
        Returns:
            bool: 是否刪除成功
        """
        id_col = config.CASE_COLUMNS.index(config.COL_CASE_ID) + 1
        
        # 尋找對應的列
        target_row = None
        for row in range(2, self.worksheet.max_row + 1):
            if self.worksheet.cell(row=row, column=id_col).value == case_id:
                target_row = row
                break
        
        if target_row:
            self.worksheet.delete_rows(target_row)
            print(f"✅ 成功刪除個案：{case_id}")
            return True
        
        print(f"❌ 錯誤：找不到個案編號 {case_id}")
        return False
    
    def get_cases_by_employee(self, employee_name: str, month: str = None) -> List[Dict]:
        """
        獲取指定員工的個案記錄
        
        Args:
            employee_name: 員工姓名
            month: 月份篩選 (可選，格式: "YYYY-MM")
        
        Returns:
            List[Dict]: 個案記錄列表
        """
        employee_col = config.CASE_COLUMNS.index(config.COL_CASE_EMPLOYEE) + 1
        date_col = config.CASE_COLUMNS.index(config.COL_CASE_DATE) + 1
        
        cases = []
        for row in range(2, self.worksheet.max_row + 1):
            emp_value = self.worksheet.cell(row=row, column=employee_col).value
            date_value = self.worksheet.cell(row=row, column=date_col).value
            
            if emp_value == employee_name:
                # 如果指定月份，進行篩選
                if month:
                    if isinstance(date_value, str) and date_value.startswith(month):
                        cases.append(self._get_case_data(row))
                    elif isinstance(date_value, datetime) and date_value.strftime("%Y-%m") == month:
                        cases.append(self._get_case_data(row))
                else:
                    cases.append(self._get_case_data(row))
        
        return cases
    
    def get_all_cases(self, month: str = None) -> List[Dict]:
        """
        獲取所有個案記錄
        
        Args:
            month: 月份篩選 (可選，格式: "YYYY-MM")
        
        Returns:
            List[Dict]: 個案記錄列表
        """
        date_col = config.CASE_COLUMNS.index(config.COL_CASE_DATE) + 1
        
        cases = []
        for row in range(2, self.worksheet.max_row + 1):
            date_value = self.worksheet.cell(row=row, column=date_col).value
            case_data = self._get_case_data(row)
            
            # 確保有個案名稱（非空白列）
            if not case_data.get(config.COL_CASE_NAME):
                continue
            
            # 如果指定月份，進行篩選
            if month:
                if isinstance(date_value, str) and date_value.startswith(month):
                    cases.append(case_data)
                elif isinstance(date_value, datetime) and date_value.strftime("%Y-%m") == month:
                    cases.append(case_data)
            else:
                cases.append(case_data)
        
        return cases
    
    def calculate_employee_hours(self, employee_name: str, month: str = None) -> Dict:
        """
        計算員工的工時統計
        
        Args:
            employee_name: 員工姓名
            month: 月份 (可選，格式: "YYYY-MM")
        
        Returns:
            Dict: 工時統計資訊
        """
        cases = self.get_cases_by_employee(employee_name, month)
        
        total_hours = 0
        case_hours = 0  # 個案時數
        admin_hours = 0  # 行政時數
        overtime_hours = 0  # 加班時數
        
        daily_hours = {}  # 記錄每日工時，用於計算加班
        
        for case in cases:
            service_time = case.get(config.COL_CASE_TIME)
            location_type = case.get(config.COL_CASE_LOCATION_TYPE)
            date = case.get(config.COL_CASE_DATE)
            
            if not service_time:
                continue
            
            try:
                start_time, end_time = utils.parse_time_range(service_time)
                hours = utils.calculate_hours(start_time, end_time)
                
                # 累加每日工時
                date_str = str(date) if date else "未知日期"
                if date_str not in daily_hours:
                    daily_hours[date_str] = 0
                daily_hours[date_str] += hours
                
                # 區分個案時數和行政時數
                if location_type in [config.LOCATION_ADMIN, config.LOCATION_CLASS]:
                    admin_hours += hours
                else:
                    case_hours += hours
                
                total_hours += hours
            except:
                continue
        
        # 計算加班時數（每日超過12小時的部分）
        for date, hours in daily_hours.items():
            if hours > config.OVERTIME_THRESHOLD_HOURS:
                overtime_hours += (hours - config.OVERTIME_THRESHOLD_HOURS)
        
        return {
            'total_hours': round(total_hours, 2),
            'case_hours': round(case_hours, 2),
            'admin_hours': round(admin_hours, 2),
            'overtime_hours': round(overtime_hours, 2),
            'case_count': len(cases)
        }
    
    def _get_case_data(self, row: int) -> Dict:
        """
        獲取指定列的個案資料
        
        Args:
            row: 列號
        
        Returns:
            Dict: 個案資訊字典
        """
        data = {}
        for col_idx, col_name in enumerate(config.CASE_COLUMNS, start=1):
            data[col_name] = self.worksheet.cell(row=row, column=col_idx).value
        
        return data
    
    def print_employee_cases(self, employee_name: str, month: str = None):
        """
        列印員工的個案清單（用於除錯）
        
        Args:
            employee_name: 員工姓名
            month: 月份篩選 (可選)
        """
        cases = self.get_cases_by_employee(employee_name, month)
        
        if not cases:
            print(f"員工 {employee_name} 在指定期間沒有個案記錄")
            return
        
        print("\n" + "="*100)
        print(f"員工：{employee_name} 的個案記錄" + (f" ({month})" if month else ""))
        print("="*100)
        
        for case in cases:
            print(f"日期：{case[config.COL_CASE_DATE]} | "
                  f"個案：{case[config.COL_CASE_NAME]:<15} | "
                  f"時間：{case[config.COL_CASE_TIME]:<15} | "
                  f"地點：{case[config.COL_CASE_LOCATION_TYPE]:<10} | "
                  f"車馬費：${case[config.COL_CASE_TRANSPORT_FEE] or 0}")
        
        # 顯示統計
        stats = self.calculate_employee_hours(employee_name, month)
        print("-"*100)
        print(f"總時數：{stats['total_hours']}小時 | "
              f"個案時數：{stats['case_hours']}小時 | "
              f"行政時數：{stats['admin_hours']}小時 | "
              f"加班時數：{stats['overtime_hours']}小時")
        print("="*100 + "\n")
