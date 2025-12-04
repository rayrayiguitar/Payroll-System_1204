"""
自動化薪資系統 - 主程式入口
提供互動式選單介面，方便使用者操作
"""

import os
from salary_system import SalarySystem
import config


def print_menu():
    """顯示主選單"""
    print("\n" + "="*60)
    print("🏢  自動化薪資系統")
    print("="*60)
    print("1. 建立新的薪資系統檔案")
    print("2. 載入現有薪資系統檔案")
    print("3. 新增員工")
    print("4. 新增個案記錄")
    print("5. 查看員工清單")
    print("6. 查看員工個案與工時")
    print("7. 計算單一員工薪資")
    print("8. 計算所有員工薪資")
    print("9. 儲存檔案")
    print("0. 離開系統")
    print("="*60)


def main():
    """主程式"""
    system = None
    
    print("\n🎉 歡迎使用自動化薪資系統！")
    
    # 檢查是否有預設檔案
    default_path = os.path.join(config.EXCEL_OUTPUT_DIR, config.DEFAULT_EXCEL_FILENAME)
    if os.path.exists(default_path):
        print(f"\n發現現有薪資系統檔案：{default_path}")
        choice = input("是否載入此檔案？(y/n): ").strip().lower()
        if choice == 'y':
            system = SalarySystem(default_path)
    
    while True:
        print_menu()
        choice = input("\n請選擇功能 (0-9): ").strip()
        
        if choice == '1':
            # 建立新檔案
            filename = input("請輸入檔案名稱（直接按Enter使用預設名稱）: ").strip()
            if filename:
                filepath = os.path.join(config.EXCEL_OUTPUT_DIR, filename)
                if not filepath.endswith('.xlsx'):
                    filepath += '.xlsx'
            else:
                filepath = None
            
            system = SalarySystem(filepath)
            print(f"✅ 已建立新檔案：{system.excel_path}")
        
        elif choice == '2':
            # 載入現有檔案
            filepath = input("請輸入檔案路徑: ").strip()
            if os.path.exists(filepath):
                system = SalarySystem(filepath)
            else:
                print(f"❌ 檔案不存在：{filepath}")
        
        elif choice == '3':
            # 新增員工
            if not system:
                print("❌ 請先建立或載入薪資系統檔案")
                continue
            
            print("\n--- 新增員工 ---")
            name = input("員工姓名: ").strip()
            print(f"員工身份：1.{config.EMPLOYEE_TYPE_FULL_TIME}  2.{config.EMPLOYEE_TYPE_PART_TIME}")
            emp_type_choice = input("請選擇 (1/2): ").strip()
            emp_type = config.EMPLOYEE_TYPE_FULL_TIME if emp_type_choice == '1' else config.EMPLOYEE_TYPE_PART_TIME
            phone = input("聯絡電話（可選）: ").strip()
            email = input("Email（可選）: ").strip()
            notes = input("備註（可選）: ").strip()
            
            system.add_employee(name, emp_type, phone, email, notes)
        
        elif choice == '4':
            # 新增個案記錄
            if not system:
                print("❌ 請先建立或載入薪資系統檔案")
                continue
            
            print("\n--- 新增個案記錄 ---")
            date = input("日期 (YYYY-MM-DD，例: 2025-12-02): ").strip()
            case_name = input("個案名稱: ").strip()
            age = int(input("年齡: ").strip())
            service_time = input("服務時間 (HH:MM-HH:MM，例: 09:00-17:00): ").strip()
            
            print(f"\n地點類型:")
            for idx, loc in enumerate(config.LOCATION_TYPES, 1):
                print(f"{idx}. {loc}")
            loc_choice = int(input("請選擇 (1-5): ").strip())
            location_type = config.LOCATION_TYPES[loc_choice - 1]
            
            location_addr = input("地點地址: ").strip()
            transport_fee = float(input("車馬費: ").strip() or "0")
            employee = input("接案人姓名: ").strip()
            
            is_night = input("是否夜間 (y/n): ").strip().lower() == 'y'
            is_special = input("是否特照 (y/n): ").strip().lower() == 'y'
            notes = input("備註（可選）: ").strip()
            
            system.add_case(date, case_name, age, service_time, location_type,
                          location_addr, transport_fee, employee, is_night, is_special, notes)
        
        elif choice == '5':
            # 查看員工清單
            if not system:
                print("❌ 請先建立或載入薪資系統檔案")
                continue
            
            system.employee_manager.print_all_employees()
        
        elif choice == '6':
            # 查看員工個案與工時
            if not system:
                print("❌ 請先建立或載入薪資系統檔案")
                continue
            
            employee_name = input("請輸入員工姓名: ").strip()
            month = input("請輸入月份 (YYYY-MM，可選): ").strip() or None
            
            system.case_manager.print_employee_cases(employee_name, month)
        
        elif choice == '7':
            # 計算單一員工薪資
            if not system:
                print("❌ 請先建立或載入薪資系統檔案")
                continue
            
            employee_name = input("請輸入員工姓名: ").strip()
            month = input("請輸入月份 (YYYY-MM，可選): ").strip() or None
            
            system.print_employee_summary(employee_name, month)
        
        elif choice == '8':
            # 計算所有員工薪資
            if not system:
                print("❌ 請先建立或載入薪資系統檔案")
                continue
            
            month = input("請輸入月份 (YYYY-MM，可選): ").strip() or None
            system.calculate_all_salaries(month)
        
        elif choice == '9':
            # 儲存檔案
            if not system:
                print("❌ 請先建立或載入薪資系統檔案")
                continue
            
            system.save()
        
        elif choice == '0':
            # 離開
            if system:
                save_choice = input("\n是否儲存後離開？(y/n): ").strip().lower()
                if save_choice == 'y':
                    system.save()
            
            print("\n👋 感謝使用自動化薪資系統，再見！\n")
            break
        
        else:
            print("❌ 無效的選項，請重新選擇")


if __name__ == "__main__":
    main()
