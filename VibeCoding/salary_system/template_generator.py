"""
自動化薪資系統 - Excel模板生成器
自動建立標準化的Excel工作簿模板，包含所有必要的工作表與格式
"""

import openpyxl
from openpyxl.workbook import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
import os
import config
import utils


class TemplateGenerator:
    """Excel模板生成器"""
    
    def __init__(self):
        self.workbook = None
        
    def create_template(self, filename: str = None) -> Workbook:
        """
        建立完整的Excel模板
        
        Args:
            filename: 輸出檔案名稱（可選）
        
        Returns:
            Workbook: Excel工作簿物件
        """
        self.workbook = Workbook()
        
        # 移除預設工作表
        if 'Sheet' in self.workbook.sheetnames:
            del self.workbook['Sheet']
        
        # 建立各工作表
        self._create_employee_sheet()
        self._create_case_sheet()
        # 時間表已移除，不再需要
        # self._create_timesheet_sheet()
        self._create_salary_summary_sheet()
        
        # 如果指定檔名，則儲存
        if filename:
            self.save(filename)
        
        return self.workbook
    
    def _create_employee_sheet(self):
        """建立員工名單工作表"""
        ws = self.workbook.create_sheet(config.SHEET_EMPLOYEES)
        
        # 寫入標題列
        for col_idx, col_name in enumerate(config.EMPLOYEE_COLUMNS, start=1):
            ws.cell(row=1, column=col_idx, value=col_name)
        
        # 套用標題樣式
        utils.apply_header_style(ws, 1, len(config.EMPLOYEE_COLUMNS))
        
        # 設定員工身份的下拉選單驗證（從第2列開始，預留100列）
        emp_type_col = config.EMPLOYEE_COLUMNS.index(config.COL_EMP_TYPE) + 1
        dv = DataValidation(type="list", formula1=f'"{",".join(config.EMPLOYEE_TYPES)}"')
        dv.add(f'{openpyxl.utils.get_column_letter(emp_type_col)}2:'
               f'{openpyxl.utils.get_column_letter(emp_type_col)}101')
        ws.add_data_validation(dv)
        
        # 自動調整欄寬
        utils.auto_adjust_column_width(ws)
        
        # 凍結標題列
        ws.freeze_panes = 'A2'
    
    def _create_case_sheet(self):
        """建立個案記錄工作表"""
        ws = self.workbook.create_sheet(config.SHEET_CASES)
        
        # 寫入標題列
        for col_idx, col_name in enumerate(config.CASE_COLUMNS, start=1):
            ws.cell(row=1, column=col_idx, value=col_name)
        
        # 套用標題樣式
        utils.apply_header_style(ws, 1, len(config.CASE_COLUMNS))
        
        # 設定地點類型下拉選單
        location_col = config.CASE_COLUMNS.index(config.COL_CASE_LOCATION_TYPE) + 1
        dv_location = DataValidation(type="list", formula1=f'"{",".join(config.LOCATION_TYPES)}"')
        dv_location.add(f'{openpyxl.utils.get_column_letter(location_col)}2:'
                       f'{openpyxl.utils.get_column_letter(location_col)}1001')
        ws.add_data_validation(dv_location)
        
        # 設定是否夜間下拉選單
        night_col = config.CASE_COLUMNS.index(config.COL_CASE_IS_NIGHT) + 1
        dv_night = DataValidation(type="list", formula1='"是,否"')
        dv_night.add(f'{openpyxl.utils.get_column_letter(night_col)}2:'
                    f'{openpyxl.utils.get_column_letter(night_col)}1001')
        ws.add_data_validation(dv_night)
        
        # 設定是否特照下拉選單
        special_col = config.CASE_COLUMNS.index(config.COL_CASE_IS_SPECIAL) + 1
        dv_special = DataValidation(type="list", formula1='"是,否"')
        dv_special.add(f'{openpyxl.utils.get_column_letter(special_col)}2:'
                      f'{openpyxl.utils.get_column_letter(special_col)}1001')
        ws.add_data_validation(dv_special)
        
        # 設定接案人下拉選單（連結到員工名單表）
        employee_col = config.CASE_COLUMNS.index(config.COL_CASE_EMPLOYEE) + 1
        # 這裡使用動態範圍，會隨著員工名單增加而更新
        dv_employee = DataValidation(
            type="list",
            formula1=f'={config.SHEET_EMPLOYEES}!$B$2:$B$101',
            allow_blank=True
        )
        dv_employee.add(f'{openpyxl.utils.get_column_letter(employee_col)}2:'
                       f'{openpyxl.utils.get_column_letter(employee_col)}1001')
        ws.add_data_validation(dv_employee)
        
        # 自動調整欄寬
        utils.auto_adjust_column_width(ws)
        
        # 凍結標題列
        ws.freeze_panes = 'A2'
    
    def _create_timesheet_sheet(self):
        """建立時間表工作表"""
        ws = self.workbook.create_sheet(config.SHEET_TIMESHEET)
        
        # 寫入標題列
        for col_idx, col_name in enumerate(config.TIMESHEET_COLUMNS, start=1):
            ws.cell(row=1, column=col_idx, value=col_name)
        
        # 套用標題樣式
        utils.apply_header_style(ws, 1, len(config.TIMESHEET_COLUMNS))
        
        # 設定員工姓名下拉選單（連結到員工名單表）
        employee_col = config.TIMESHEET_COLUMNS.index(config.COL_TIME_EMPLOYEE) + 1
        dv_employee = DataValidation(
            type="list",
            formula1=f'={config.SHEET_EMPLOYEES}!$B$2:$B$101',
            allow_blank=True
        )
        dv_employee.add(f'{openpyxl.utils.get_column_letter(employee_col)}2:'
                       f'{openpyxl.utils.get_column_letter(employee_col)}101')
        ws.add_data_validation(dv_employee)
        
        # 自動調整欄寬
        utils.auto_adjust_column_width(ws)
        
        # 凍結標題列
        ws.freeze_panes = 'A2'
    
    def _create_salary_summary_sheet(self):
        """建立薪資總結工作表"""
        ws = self.workbook.create_sheet(config.SHEET_SALARY_SUMMARY)
        
        # 寫入標題列
        for col_idx, col_name in enumerate(config.SALARY_COLUMNS, start=1):
            ws.cell(row=1, column=col_idx, value=col_name)
        
        # 套用標題樣式
        utils.apply_header_style(ws, 1, len(config.SALARY_COLUMNS))
        
        # 自動調整欄寬
        utils.auto_adjust_column_width(ws)
        
        # 凍結標題列
        ws.freeze_panes = 'A2'
    
    def save(self, filename: str):
        """
        儲存Excel檔案
        
        Args:
            filename: 檔案路徑
        """
        # 確保輸出目錄存在
        output_dir = os.path.dirname(filename)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        self.workbook.save(filename)
        print(f"✅ Excel模板已建立: {filename}")


def create_new_salary_file(filename: str = None) -> str:
    """
    快速建立新的薪資系統Excel檔案
    
    Args:
        filename: 檔案名稱（可選，預設使用config中的設定）
    
    Returns:
        str: 建立的檔案路徑
    """
    if filename is None:
        # 確保輸出目錄存在
        if not os.path.exists(config.EXCEL_OUTPUT_DIR):
            os.makedirs(config.EXCEL_OUTPUT_DIR)
        filename = os.path.join(config.EXCEL_OUTPUT_DIR, config.DEFAULT_EXCEL_FILENAME)
    
    generator = TemplateGenerator()
    generator.create_template(filename)
    
    return filename


if __name__ == "__main__":
    # 測試：建立範例模板
    print("建立Excel模板...")
    filepath = create_new_salary_file()
    print(f"完成！檔案位置: {filepath}")
