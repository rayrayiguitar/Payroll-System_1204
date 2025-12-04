"""
自動化薪資系統 - 薪資計算模組
執行薪資計算邏輯，整合工時、津貼、加班費等計算
"""

import openpyxl
from typing import Dict, List
import config
import utils
from case_manager import CaseManager


class SalaryCalculator:
    """薪資計算類別"""
    
    def __init__(self, workbook: openpyxl.Workbook):
        """
        初始化薪資計算器
        
        Args:
            workbook: Excel工作簿物件
        """
        self.workbook = workbook
        self.case_manager = CaseManager(workbook)
    
    def calculate_employee_salary(self, employee_name: str, employee_type: str, 
                                  month: str = None) -> Dict:
        """
        計算員工薪資
        
        Args:
            employee_name: 員工姓名
            employee_type: 員工身份（正職/兼職）
            month: 月份 (可選，格式: "YYYY-MM")
        
        Returns:
            Dict: 薪資計算結果（包含詳細計算資訊）
        """
        # 獲取員工的所有個案
        cases = self.case_manager.get_cases_by_employee(employee_name, month)
        
        if not cases:
            return self._empty_salary_result(employee_name, employee_type, month)
        
        # 初始化計算變數
        total_hours = 0
        base_pay = 0
        location_allowance = 0
        night_allowance = 0
        special_allowance = 0
        overtime_pay = 0
        meal_allowance = 0
        transport_fee_total = 0
        admin_pay = 0
        admin_hours = 0
        
        # 詳細資訊統計
        night_hours = 0
        special_hours = 0
        location_hours = 0
        total_overtime_hours = 0
        meal_count = 0
        
        # 主要地點類型（取最常出現的）
        location_types = []
        
        daily_hours = {}  # 記錄每日工時
        daily_cases = {}  # 記錄每日個案詳情
        daily_time_spans = {}  # 記錄每日實際工作時段（最早到最晚）
        
        # 逐一處理每個個案
        for case in cases:
            date = str(case.get(config.COL_CASE_DATE, "未知日期"))
            service_time = case.get(config.COL_CASE_TIME)
            location_type = case.get(config.COL_CASE_LOCATION_TYPE)
            is_night = case.get(config.COL_CASE_IS_NIGHT) == "是"
            is_special = case.get(config.COL_CASE_IS_SPECIAL) == "是"
            transport_fee = utils.safe_float(case.get(config.COL_CASE_TRANSPORT_FEE))
            
            if not service_time:
                continue
            
            try:
                start_time, end_time = utils.parse_time_range(service_time)
                hours = utils.calculate_hours(start_time, end_time)
            except:
                continue
            
            # 記錄每日工時
            if date not in daily_hours:
                daily_hours[date] = 0
                daily_cases[date] = []
            daily_hours[date] += hours
            daily_cases[date].append({
                'hours': hours,
                'location_type': location_type,
                'service_time': service_time,
                'is_special': is_special
            })
            
            # 累加車馬費
            transport_fee_total += transport_fee
            
            # 計算該個案的時薪
            if location_type in [config.LOCATION_ADMIN, config.LOCATION_CLASS]:
                # 行政班/上課：只有$35/hr
                admin_pay += hours * config.ADMIN_CLASS_RATE
                admin_hours += hours
            else:
                # 一般個案：需要計算底薪、地點加給、津貼
                
                # 記錄每日實際工作時段（用於底薪計算）
                # 將時間轉換為 datetime 物件以便比較
                from datetime import datetime
                start_dt = datetime.strptime(start_time, "%H:%M")
                end_dt = datetime.strptime(end_time, "%H:%M")
                
                # 處理跨日情況
                if end_dt < start_dt:
                    from datetime import timedelta
                    end_dt += timedelta(days=1)
                
                if date not in daily_time_spans:
                    daily_time_spans[date] = {
                        'start': start_dt,
                        'end': end_dt,
                        'total_hours': 0  # 將在後面計算
                    }
                else:
                    # 更新為更早的開始時間和更晚的結束時間
                    current_start = daily_time_spans[date]['start']
                    current_end = daily_time_spans[date]['end']
                    
                    daily_time_spans[date]['start'] = min(current_start, start_dt)
                    daily_time_spans[date]['end'] = max(current_end, end_dt)
                
                # 累加一般個案總時數（用於顯示）
                total_hours += hours
                
                # 地點加給（按每個個案分別計算）
                if location_type in [config.LOCATION_HOME, config.LOCATION_STUDIO, config.LOCATION_TWINS_STUDIO, config.LOCATION_TWINS_HOME]:
                    location_types.append(location_type)
                    location_hours += hours
                    
                    if location_type == config.LOCATION_HOME:
                        location_allowance += hours * config.LOCATION_HOME_RATE
                    elif location_type == config.LOCATION_STUDIO:
                        location_allowance += hours * config.LOCATION_STUDIO_RATE
                    elif location_type == config.LOCATION_TWINS_STUDIO:
                        location_allowance += hours * config.LOCATION_TWINS_STUDIO_RATE
                    elif location_type == config.LOCATION_TWINS_HOME:
                        location_allowance += hours * config.LOCATION_TWINS_HOME_RATE
                
                # 夜間津貼 - 自動計算與夜間時段重疊的時數（按每個個案分別計算）
                actual_night_hours = utils.calculate_night_hours(start_time, end_time)
                if actual_night_hours > 0:
                    night_allowance += actual_night_hours * config.NIGHT_ALLOWANCE
                    night_hours += actual_night_hours
                
                # 特照津貼（按每個個案分別計算）
                if is_special:
                    special_allowance += hours * config.SPECIAL_CARE_ALLOWANCE
                    special_hours += hours
        
        # 計算底薪：基於每日實際工作時段（從最早到最晚）
        base_hours_actual = 0  # 實際底薪時數（基於時段合併）
        for date, time_span in daily_time_spans.items():
            start_dt = time_span['start']
            end_dt = time_span['end']
            
            # 計算實際工作時段的小時數
            duration_seconds = (end_dt - start_dt).total_seconds()
            daily_span_hours = duration_seconds / 3600
            
            # 累加底薪
            base_pay += daily_span_hours * config.BASE_HOURLY_RATE
            base_hours_actual += daily_span_hours
        
        # 計算伙食費（根據每日工時）
        for date, hours in daily_hours.items():
            if hours >= config.MEAL_THRESHOLD_HOURS:
                meal_allowance += config.MEAL_ALLOWANCE_DOUBLE
                meal_count += 2
            elif hours > 0:
                meal_allowance += config.MEAL_ALLOWANCE_SINGLE
                meal_count += 1
        
        # 計算加班費（每日超過12小時的部分）
        avg_overtime_rate = 0
        for date, hours in daily_hours.items():
            if hours > config.OVERTIME_THRESHOLD_HOURS:
                overtime_hours = hours - config.OVERTIME_THRESHOLD_HOURS
                total_overtime_hours += overtime_hours
                
                # 計算該日的平均時薪（用於計算加班費）
                day_cases = daily_cases[date]
                avg_hourly_rate = self._calculate_average_hourly_rate(day_cases)
                
                # 加班費 = 加班時數 × 平均時薪 × (1.34 - 1)
                # 因為底薪和津貼在前面已經算過一次了，這裡只算額外加給的部分
                overtime_pay += overtime_hours * avg_hourly_rate * (config.OVERTIME_MULTIPLIER - 1)
                
                # 記錄平均加班時薪（用於顯示）
                if total_overtime_hours > 0:
                    avg_overtime_rate = avg_hourly_rate
        
        # 計算總薪資
        total_salary = (base_pay + location_allowance + night_allowance + 
                       special_allowance + overtime_pay + meal_allowance + 
                       transport_fee_total + admin_pay)
        
        # 計算單價
        base_rate = config.BASE_HOURLY_RATE
        location_rate = location_allowance / location_hours if location_hours > 0 else 0
        night_rate = config.NIGHT_ALLOWANCE if night_hours > 0 else 0
        special_rate = config.SPECIAL_CARE_ALLOWANCE if special_hours > 0 else 0
        
        # 確定主要地點類型（最常出現的）
        main_location_type = ""
        if location_types:
            main_location_type = max(set(location_types), key=location_types.count)
        
        # 計算正常時數和加班時數
        normal_hours = total_hours - total_overtime_hours
        
        return {
            config.COL_SAL_EMPLOYEE: employee_name,
            config.COL_SAL_TYPE: employee_type,
            config.COL_SAL_MONTH: month or "全部",
            
            # 時數統計
            config.COL_SAL_TOTAL_HOURS: round(total_hours, 2),
            config.COL_SAL_NORMAL_HOURS: round(normal_hours, 2),
            config.COL_SAL_OVERTIME_HOURS: round(total_overtime_hours, 2),
            
            # 底薪詳細
            config.COL_SAL_BASE_HOURS: round(base_hours_actual, 2),
            config.COL_SAL_BASE_RATE: round(base_rate, 2),
            config.COL_SAL_BASE_PAY: round(base_pay, 2),
            
            # 地點加給詳細
            config.COL_SAL_LOCATION_TYPE: main_location_type,
            config.COL_SAL_LOCATION_HOURS: round(location_hours, 2),
            config.COL_SAL_LOCATION_RATE: round(location_rate, 2),
            config.COL_SAL_LOCATION_ALLOWANCE: round(location_allowance, 2),
            
            # 夜間津貼詳細
            config.COL_SAL_NIGHT_HOURS: round(night_hours, 2),
            config.COL_SAL_NIGHT_RATE: round(night_rate, 2),
            config.COL_SAL_NIGHT_ALLOWANCE: round(night_allowance, 2),
            
            # 特照津貼詳細
            config.COL_SAL_SPECIAL_HOURS: round(special_hours, 2),
            config.COL_SAL_SPECIAL_RATE: round(special_rate, 2),
            config.COL_SAL_SPECIAL_ALLOWANCE: round(special_allowance, 2),
            
            # 加班費詳細
            config.COL_SAL_OVERTIME_AVG_RATE: round(avg_overtime_rate, 2),
            config.COL_SAL_OVERTIME_MULTIPLIER: config.OVERTIME_MULTIPLIER,
            config.COL_SAL_OVERTIME_PAY: round(overtime_pay, 2),
            
            # 伙食費詳細
            config.COL_SAL_MEAL_COUNT: meal_count,
            config.COL_SAL_MEAL_ALLOWANCE: round(meal_allowance, 2),
            
            # 其他項目
            config.COL_SAL_TRANSPORT_FEE: round(transport_fee_total, 2),
            config.COL_SAL_ADMIN_HOURS: round(admin_hours, 2),
            config.COL_SAL_ADMIN_PAY: round(admin_pay, 2),
            config.COL_SAL_LEAVE_DEDUCTION: 0,  # 假別扣款（待實作）
            config.COL_SAL_OTHER: 0,
            
            # 總薪資
            config.COL_SAL_TOTAL: round(total_salary, 2),
            
            # 額外資訊（用於Streamlit顯示，不寫入Excel）
            '_cases': cases,  # 個案列表
            '_daily_hours': daily_hours  # 每日工時
        }
    
    def _calculate_average_hourly_rate(self, day_cases: List[Dict]) -> float:
        """
        計算當日的平均時薪（用於加班費計算）
        
        Args:
            day_cases: 當日所有個案列表
        
        Returns:
            float: 平均時薪
        """
        total_hours = 0
        total_pay = 0
        
        for case in day_cases:
            hours = case['hours']
            location_type = case['location_type']
            service_time = case.get('service_time', '')
            is_special = case['is_special']
            
            # 計算該個案的時薪
            if location_type in [config.LOCATION_ADMIN, config.LOCATION_CLASS]:
                hourly_rate = config.ADMIN_CLASS_RATE
            else:
                hourly_rate = config.BASE_HOURLY_RATE
                
                # 加上地點加給
                if location_type == config.LOCATION_HOME:
                    hourly_rate += config.LOCATION_HOME_RATE
                elif location_type == config.LOCATION_STUDIO:
                    hourly_rate += config.LOCATION_STUDIO_RATE
                elif location_type == config.LOCATION_TWINS_STUDIO:
                    hourly_rate += config.LOCATION_TWINS_STUDIO_RATE
                elif location_type == config.LOCATION_TWINS_HOME:
                    hourly_rate += config.LOCATION_TWINS_HOME_RATE
                
                # 加上津貼（夜間津貼需要按比例計算）
                if service_time:
                    try:
                        start, end = utils.parse_time_range(service_time)
                        actual_night_hours = utils.calculate_night_hours(start, end)
                        # 夜間津貼按比例加到時薪中
                        if hours > 0:
                            hourly_rate += (actual_night_hours / hours) * config.NIGHT_ALLOWANCE
                    except:
                        pass
                
                if is_special:
                    hourly_rate += config.SPECIAL_CARE_ALLOWANCE
            
            total_hours += hours
            total_pay += hours * hourly_rate
        
        return total_pay / total_hours if total_hours > 0 else 0
    
    def _empty_salary_result(self, employee_name: str, employee_type: str, month: str) -> Dict:
        """
        返回空的薪資結果（沒有個案記錄時）
        
        Args:
            employee_name: 員工姓名
            employee_type: 員工身份
            month: 月份
        
        Returns:
            Dict: 空薪資結果
        """
        return {
            config.COL_SAL_EMPLOYEE: employee_name,
            config.COL_SAL_TYPE: employee_type,
            config.COL_SAL_MONTH: month or "全部",
            
            # 時數統計
            config.COL_SAL_TOTAL_HOURS: 0,
            config.COL_SAL_NORMAL_HOURS: 0,
            config.COL_SAL_OVERTIME_HOURS: 0,
            
            # 底薪詳細
            config.COL_SAL_BASE_HOURS: 0,
            config.COL_SAL_BASE_RATE: config.BASE_HOURLY_RATE,
            config.COL_SAL_BASE_PAY: 0,
            
            # 地點加給詳細
            config.COL_SAL_LOCATION_TYPE: "",
            config.COL_SAL_LOCATION_HOURS: 0,
            config.COL_SAL_LOCATION_RATE: 0,
            config.COL_SAL_LOCATION_ALLOWANCE: 0,
            
            # 夜間津貼詳細
            config.COL_SAL_NIGHT_HOURS: 0,
            config.COL_SAL_NIGHT_RATE: 0,
            config.COL_SAL_NIGHT_ALLOWANCE: 0,
            
            # 特照津貼詳細
            config.COL_SAL_SPECIAL_HOURS: 0,
            config.COL_SAL_SPECIAL_RATE: 0,
            config.COL_SAL_SPECIAL_ALLOWANCE: 0,
            
            # 加班費詳細
            config.COL_SAL_OVERTIME_AVG_RATE: 0,
            config.COL_SAL_OVERTIME_MULTIPLIER: config.OVERTIME_MULTIPLIER,
            config.COL_SAL_OVERTIME_PAY: 0,
            
            # 伙食費詳細
            config.COL_SAL_MEAL_COUNT: 0,
            config.COL_SAL_MEAL_ALLOWANCE: 0,
            
            # 其他項目
            config.COL_SAL_TRANSPORT_FEE: 0,
            config.COL_SAL_ADMIN_HOURS: 0,
            config.COL_SAL_ADMIN_PAY: 0,
            config.COL_SAL_LEAVE_DEDUCTION: 0,
            config.COL_SAL_OTHER: 0,
            
            # 總薪資
            config.COL_SAL_TOTAL: 0,
            
            # 額外資訊
            '_cases': [],
            '_daily_hours': {}
        }
    
    def write_salary_to_sheet(self, salary_data: Dict) -> bool:
        """
        將薪資計算結果寫入薪資總結工作表
        
        Args:
            salary_data: 薪資資料字典
        
        Returns:
            bool: 是否寫入成功
        """
        ws = utils.get_or_create_sheet(self.workbook, config.SHEET_SALARY_SUMMARY)
        
        # 找到下一個空白列
        next_row = ws.max_row + 1
        
        # 寫入資料
        for col_idx, col_name in enumerate(config.SALARY_COLUMNS, start=1):
            value = salary_data.get(col_name, 0)
            ws.cell(row=next_row, column=col_idx, value=value)
        
        return True
    
    def apply_grouping(self, ws):
        """
        套用欄位群組（折疊詳細欄位）
        
        Args:
            ws: Worksheet 物件
        """
        # 設定群組並預設隱藏
        # 底薪詳細 (G-H) -> I
        ws.column_dimensions.group('G', 'H', hidden=True)
        
        # 地點加給詳細 (J-L) -> M
        ws.column_dimensions.group('J', 'L', hidden=True)
        
        # 夜間津貼詳細 (N-O) -> P
        ws.column_dimensions.group('N', 'O', hidden=True)
        
        # 特照津貼詳細 (Q-R) -> S
        ws.column_dimensions.group('Q', 'R', hidden=True)
        
        # 加班費詳細 (T-U) -> V
        ws.column_dimensions.group('T', 'U', hidden=True)
        
        # 伙食費詳細 (W) -> X
        ws.column_dimensions.group('W', 'W', hidden=True)
        
        # 行政/上課詳細 (Z) -> AA
        ws.column_dimensions.group('Z', 'Z', hidden=True)
        
        # 假別與其他 (AB-AC) -> AD (總薪資)
        ws.column_dimensions.group('AB', 'AC', hidden=True)
    
    def print_salary_summary(self, salary_data: Dict):
        """
        列印薪資總結（用於除錯）
        
        Args:
            salary_data: 薪資資料字典
        """
        print("\n" + "="*80)
        print(f"薪資總結 - {salary_data[config.COL_SAL_EMPLOYEE]} ({salary_data[config.COL_SAL_TYPE]})")
        if salary_data[config.COL_SAL_MONTH]:
            print(f"月份：{salary_data[config.COL_SAL_MONTH]}")
        print("="*80)
        print(f"總工作時數：     {salary_data[config.COL_SAL_TOTAL_HOURS]:<10} 小時")
        print(f"底薪總額：       ${salary_data[config.COL_SAL_BASE_PAY]:<10,.0f}")
        print(f"地點加給：       ${salary_data[config.COL_SAL_LOCATION_ALLOWANCE]:<10,.0f}")
        print(f"夜間津貼：       ${salary_data[config.COL_SAL_NIGHT_ALLOWANCE]:<10,.0f}")
        print(f"特照津貼：       ${salary_data[config.COL_SAL_SPECIAL_ALLOWANCE]:<10,.0f}")
        print(f"加班費：         ${salary_data[config.COL_SAL_OVERTIME_PAY]:<10,.0f}")
        print(f"伙食費：         ${salary_data[config.COL_SAL_MEAL_ALLOWANCE]:<10,.0f}")
        print(f"車馬費總計：     ${salary_data[config.COL_SAL_TRANSPORT_FEE]:<10,.0f}")
        print(f"行政/上課薪資：  ${salary_data[config.COL_SAL_ADMIN_PAY]:<10,.0f}")
        print("-"*80)
        print(f"總薪資：         ${salary_data[config.COL_SAL_TOTAL]:<10,.0f}")
        print("="*80 + "\n")
