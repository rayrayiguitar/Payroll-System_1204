"""
自動化薪資系統 - 主控制器
整合所有功能模組，提供統一的API介面
"""

import openpyxl
from typing import Optional
import os
import config
from template_generator import TemplateGenerator
from employee_manager import EmployeeManager
from case_manager import CaseManager
from salary_calculator import SalaryCalculator


class SalarySystem:
    """薪資系統主控制器"""
    
    def __init__(self, excel_path: str = None):
        """
        初始化薪資系統
        
        Args:
            excel_path: Excel檔案路徑（如果不存在會自動建立）
        """
        self.excel_path = excel_path
        self.workbook = None
        self.employee_manager = None
        self.case_manager = None
        self.salary_calculator = None
        
        # 載入或建立Excel檔案
        if excel_path and os.path.exists(excel_path):
            self.load_existing_file(excel_path)
        else:
            self.create_new_file(excel_path)
    
    def create_new_file(self, excel_path: str = None):
        """
        建立新的Excel檔案
        
        Args:
            excel_path: 檔案路徑（可選）
        """
        if excel_path is None:
            if not os.path.exists(config.EXCEL_OUTPUT_DIR):
                os.makedirs(config.EXCEL_OUTPUT_DIR)
            excel_path = os.path.join(config.EXCEL_OUTPUT_DIR, config.DEFAULT_EXCEL_FILENAME)
        
        self.excel_path = excel_path
        
        # 建立模板
        template = TemplateGenerator()
        self.workbook = template.create_template()
        
        # 初始化各功能模組
        self._initialize_managers()
        
        # 儲存檔案
        self.save()
        print(f"✅ 已建立新的薪資系統檔案：{self.excel_path}")
    
    def load_existing_file(self, excel_path: str):
        """
        載入現有的Excel檔案
        
        Args:
            excel_path: 檔案路徑
        """
        self.excel_path = excel_path
        self.workbook = openpyxl.load_workbook(excel_path)
        self._initialize_managers()
        print(f"✅ 已載入薪資系統檔案：{self.excel_path}")
    
    def _initialize_managers(self):
        """初始化所有管理器"""
        self.employee_manager = EmployeeManager(self.workbook)
        self.case_manager = CaseManager(self.workbook)
        self.salary_calculator = SalaryCalculator(self.workbook)
    
    def save(self):
        """儲存Excel檔案"""
        if self.workbook and self.excel_path:
            # 確保輸出目錄存在
            output_dir = os.path.dirname(self.excel_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            self.workbook.save(self.excel_path)
            print(f"💾 已儲存至：{self.excel_path}")
    
    def add_employee(self, name: str, emp_type: str, phone: str = "", 
                    email: str = "", notes: str = "") -> bool:
        """
        新增員工
        
        Args:
            name: 員工姓名
            emp_type: 員工身份（正職/兼職）
            phone: 聯絡電話
            email: Email
            notes: 備註
        
        Returns:
            bool: 是否新增成功
        """
        result = self.employee_manager.add_employee(name, emp_type, phone, email, notes)
        if result:
            self.save()
        return result
    
    def add_case(self, date: str, case_name: str, age: int, service_time: str,
                 location_type: str, location_addr: str, transport_fee: float,
                 employee: str, is_special: bool = False,
                 notes: str = "") -> bool:
        """
        新增個案記錄
        
        Args:
            date: 日期 (YYYY-MM-DD)
            case_name: 個案名稱
            age: 年齡
            service_time: 服務時間 (例: "09:00-17:00")
            location_type: 地點類型
            location_addr: 地點地址
            transport_fee: 車馬費
            employee: 接案人姓名
            is_special: 是否特照
            notes: 備註
        
        Returns:
            bool: 是否新增成功
        """
        result = self.case_manager.add_case(
            date, case_name, age, service_time, location_type,
            location_addr, transport_fee, employee, is_special, notes
        )
        if result:
            self.save()
        return result
    
    def delete_case(self, case_id: str) -> bool:
        """
        刪除個案記錄
        
        Args:
            case_id: 個案編號
            
        Returns:
            bool: 是否刪除成功
        """
        result = self.case_manager.delete_case(case_id)
        if result:
            self.save()
        return result
    
    def calculate_salary(self, employee_name: str, month: str = None) -> dict:
        """
        計算員工薪資
        
        Args:
            employee_name: 員工姓名
            month: 月份 (可選，格式: "YYYY-MM")
        
        Returns:
            dict: 薪資計算結果
        """
        # 獲取員工資訊
        employee = self.employee_manager.get_employee_by_name(employee_name)
        if not employee:
            print(f"❌ 錯誤：找不到員工 '{employee_name}'")
            return None
        
        employee_type = employee.get(config.COL_EMP_TYPE)
        
        # 計算薪資
        salary_data = self.salary_calculator.calculate_employee_salary(
            employee_name, employee_type, month
        )
        
        return salary_data
    
    def calculate_all_salaries(self, month: str = None):
        """
        計算所有員工的薪資並寫入薪資總結表
        
        Args:
            month: 月份 (可選，格式: "YYYY-MM")
        """
        employees = self.employee_manager.get_all_employees()
        
        if not employees:
            print("❌ 沒有員工資料")
            return
        
        print(f"\n開始計算薪資..." + (f" ({month})" if month else ""))
        print("="*80)
        
        # 清空薪資總結表（保留標題列）
        salary_sheet = self.workbook[config.SHEET_SALARY_SUMMARY]
        if salary_sheet.max_row > 1:
            # 計算要刪除的行數（從第2行到最後一行）
            rows_to_delete = salary_sheet.max_row - 1
            salary_sheet.delete_rows(2, rows_to_delete)
        
        # 計算每位員工的薪資
        for employee in employees:
            name = employee.get(config.COL_EMP_NAME)
            emp_type = employee.get(config.COL_EMP_TYPE)
            
            salary_data = self.salary_calculator.calculate_employee_salary(name, emp_type, month)
            
            # 寫入薪資總結表
            self.salary_calculator.write_salary_to_sheet(salary_data)
            
            # 顯示總結
            print(f"✅ {name} ({emp_type}): 總薪資 ${salary_data[config.COL_SAL_TOTAL]:,.0f}")
        
        print("="*80)
        self.save()
        print("✅ 所有員工薪資計算完成！")
    
    def get_employee_list(self):
        """獲取所有員工清單"""
        return self.employee_manager.get_all_employees()
    
    def get_employee_cases(self, employee_name: str, month: str = None):
        """獲取員工的個案記錄"""
        return self.case_manager.get_cases_by_employee(employee_name, month)
    
    def print_employee_summary(self, employee_name: str, month: str = None):
        """
        列印員工的完整總結（個案記錄 + 薪資）
        
        Args:
            employee_name: 員工姓名
            month: 月份 (可選)
        """
        # 列印個案記錄
        self.case_manager.print_employee_cases(employee_name, month)
        
        # 計算並列印薪資
        salary_data = self.calculate_salary(employee_name, month)
        if salary_data:
            self.salary_calculator.print_salary_summary(salary_data)


# 便利函式
def create_salary_system(excel_path: str = None) -> SalarySystem:
    """
    建立或載入薪資系統
    
    Args:
        excel_path: Excel檔案路徑（可選）
    
    Returns:
        SalarySystem: 薪資系統物件
    """
    return SalarySystem(excel_path)
