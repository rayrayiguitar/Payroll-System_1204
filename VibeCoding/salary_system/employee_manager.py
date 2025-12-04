"""
自動化薪資系統 - 員工管理模組
處理員工資料的新增、查詢、更新功能
"""

import openpyxl
from typing import List, Dict, Optional
import config
import utils


class EmployeeManager:
    """員工管理類別"""
    
    def __init__(self, workbook: openpyxl.Workbook):
        """
        初始化員工管理器
        
        Args:
            workbook: Excel工作簿物件
        """
        self.workbook = workbook
        self.worksheet = utils.get_or_create_sheet(workbook, config.SHEET_EMPLOYEES)
    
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
        # 驗證員工身份
        if not utils.validate_employee_type(emp_type):
            print(f"❌ 錯誤：無效的員工身份 '{emp_type}'，必須是 {config.EMPLOYEE_TYPES} 之一")
            return False
        
        # 檢查員工是否已存在
        if self.get_employee_by_name(name):
            print(f"❌ 錯誤：員工 '{name}' 已存在")
            return False
        
        # 找到下一個空白列
        next_row = self.worksheet.max_row + 1
        
        # 寫入資料
        row_data = [name, emp_type, phone, email, notes]
        for col_idx, value in enumerate(row_data, start=1):
            self.worksheet.cell(row=next_row, column=col_idx, value=value)
        
        print(f"✅ 成功新增員工：{name} ({emp_type})")
        return True
    
    def get_employee_by_name(self, name: str) -> Optional[Dict]:
        """
        根據姓名查詢員工
        
        Args:
            name: 員工姓名
        
        Returns:
            Dict: 員工資訊字典，若不存在則返回None
        """
        name_col = config.EMPLOYEE_COLUMNS.index(config.COL_EMP_NAME) + 1
        
        for row in range(2, self.worksheet.max_row + 1):
            cell_value = self.worksheet.cell(row=row, column=name_col).value
            if cell_value == name:
                return self._get_employee_data(row)
        
        return None
    
    def get_all_employees(self) -> List[Dict]:
        """
        獲取所有員工清單
        
        Returns:
            List[Dict]: 員工資訊列表
        """
        employees = []
        for row in range(2, self.worksheet.max_row + 1):
            emp_data = self._get_employee_data(row)
            if emp_data and emp_data.get(config.COL_EMP_NAME):  # 確保有員工姓名
                employees.append(emp_data)
        
        return employees
    
    def get_employees_by_type(self, emp_type: str) -> List[Dict]:
        """
        根據身份類型獲取員工清單
        
        Args:
            emp_type: 員工身份（正職/兼職）
        
        Returns:
            List[Dict]: 符合條件的員工列表
        """
        all_employees = self.get_all_employees()
        return [emp for emp in all_employees if emp.get(config.COL_EMP_TYPE) == emp_type]
    
    def update_employee(self, name: str, **kwargs) -> bool:
        """
        更新員工資訊
        
        Args:
            name: 員工姓名
            **kwargs: 要更新的欄位（emp_type, phone, email, notes）
        
        Returns:
            bool: 是否更新成功
        """
        name_col = config.EMPLOYEE_COLUMNS.index(config.COL_EMP_NAME) + 1
        
        for row in range(2, self.worksheet.max_row + 1):
            cell_value = self.worksheet.cell(row=row, column=name_col).value
            if cell_value == name:
                # 更新指定欄位
                if 'emp_type' in kwargs:
                    if utils.validate_employee_type(kwargs['emp_type']):
                        col = config.EMPLOYEE_COLUMNS.index(config.COL_EMP_TYPE) + 1
                        self.worksheet.cell(row=row, column=col, value=kwargs['emp_type'])
                
                if 'phone' in kwargs:
                    col = config.EMPLOYEE_COLUMNS.index(config.COL_EMP_PHONE) + 1
                    self.worksheet.cell(row=row, column=col, value=kwargs['phone'])
                
                if 'email' in kwargs:
                    col = config.EMPLOYEE_COLUMNS.index(config.COL_EMP_EMAIL) + 1
                    self.worksheet.cell(row=row, column=col, value=kwargs['email'])
                
                if 'notes' in kwargs:
                    col = config.EMPLOYEE_COLUMNS.index(config.COL_EMP_NOTES) + 1
                    self.worksheet.cell(row=row, column=col, value=kwargs['notes'])
                
                print(f"✅ 成功更新員工：{name}")
                return True
        
        print(f"❌ 錯誤：找不到員工 '{name}'")
        return False
    
    def delete_employee(self, name: str) -> bool:
        """
        刪除員工
        
        Args:
            name: 員工姓名
        
        Returns:
            bool: 是否刪除成功
        """
        name_col = config.EMPLOYEE_COLUMNS.index(config.COL_EMP_NAME) + 1
        
        for row in range(2, self.worksheet.max_row + 1):
            cell_value = self.worksheet.cell(row=row, column=name_col).value
            if cell_value == name:
                self.worksheet.delete_rows(row)
                print(f"✅ 成功刪除員工：{name}")
                return True
        
        print(f"❌ 錯誤：找不到員工 '{name}'")
        return False
    
    def get_employee_names(self) -> List[str]:
        """
        獲取所有員工姓名列表（用於下拉選單）
        
        Returns:
            List[str]: 員工姓名列表
        """
        names = []
        name_col = config.EMPLOYEE_COLUMNS.index(config.COL_EMP_NAME) + 1
        
        for row in range(2, self.worksheet.max_row + 1):
            name = self.worksheet.cell(row=row, column=name_col).value
            if name:
                names.append(name)
        
        return names
    
    def _get_employee_data(self, row: int) -> Dict:
        """
        獲取指定列的員工資料
        
        Args:
            row: 列號
        
        Returns:
            Dict: 員工資訊字典
        """
        data = {}
        for col_idx, col_name in enumerate(config.EMPLOYEE_COLUMNS, start=1):
            data[col_name] = self.worksheet.cell(row=row, column=col_idx).value
        
        return data
    
    def print_all_employees(self):
        """列印所有員工清單（用於除錯）"""
        employees = self.get_all_employees()
        
        if not employees:
            print("目前沒有員工資料")
            return
        
        print("\n" + "="*80)
        print("員工名單")
        print("="*80)
        for emp in employees:
            print(f"姓名：{emp[config.COL_EMP_NAME]:<10} | "
                  f"身份：{emp[config.COL_EMP_TYPE]:<6} | "
                  f"電話：{emp[config.COL_EMP_PHONE] or '未提供':<15}")
        print("="*80 + "\n")
