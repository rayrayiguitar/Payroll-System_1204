"""
示範程式 - 展示自動化薪資系統的基本使用方式
這個範例會建立一個測試用的薪資系統，並展示所有主要功能
"""

from salary_system import SalarySystem
import config
import os


def demo():
    """示範程式"""
    print("\n" + "="*80)
    print("🎬 自動化薪資系統 - 功能示範")
    print("="*80)
    
    # 1. 建立新的薪資系統
    print("\n📝 步驟1: 建立新的薪資系統")
    print("-" * 80)
    demo_path = os.path.join(config.EXCEL_OUTPUT_DIR, "示範薪資系統.xlsx")
    system = SalarySystem(demo_path)
    
    # 2. 新增員工
    print("\n👥 步驟2: 新增員工")
    print("-" * 80)
    system.add_employee("王小明", config.EMPLOYEE_TYPE_FULL_TIME, "0912-345-678", "ming@example.com")
    system.add_employee("李小華", config.EMPLOYEE_TYPE_PART_TIME, "0923-456-789")
    system.add_employee("張小美", config.EMPLOYEE_TYPE_FULL_TIME, "0934-567-890")
    
    # 3. 新增個案記錄
    print("\n📋 步驟3: 新增個案記錄")
    print("-" * 80)
    
    # 王小明的個案
    system.add_case(
        date="2025-12-01",
        case_name="陳爺爺",
        age=75,
        service_time="09:00-17:00",
        location_type=config.LOCATION_HOME,
        location_addr="台北市中山區",
        transport_fee=100,
        employee="王小明",
        is_night=False,
        is_special=False,
        notes="一般照護"
    )
    
    system.add_case(
        date="2025-12-02",
        case_name="林奶奶",
        age=80,
        service_time="20:00-08:00",
        location_type=config.LOCATION_HOME,
        location_addr="台北市大安區",
        transport_fee=150,
        employee="王小明",
        is_night=True,
        is_special=True,
        notes="夜間特照"
    )
    
    # 李小華的個案
    system.add_case(
        date="2025-12-01",
        case_name="黃寶寶（雙胞胎）",
        age=2,
        service_time="09:00-15:00",
        location_type=config.LOCATION_TWINS_HOME,
        location_addr="新北市板橋區",
        transport_fee=200,
        employee="李小華",
        is_night=False,
        is_special=False,
        notes="雙寶照護"
    )
    
    system.add_case(
        date="2025-12-03",
        case_name="行政工作",
        age=0,
        service_time="09:00-12:00",
        location_type=config.LOCATION_ADMIN,
        location_addr="辦公室",
        transport_fee=0,
        employee="李小華",
        is_night=False,
        is_special=False,
        notes="文書處理"
    )
    
    # 張小美的個案（測試加班）
    system.add_case(
        date="2025-12-01",
        case_name="周先生",
        age=65,
        service_time="08:00-22:00",  # 14小時，超過12小時會算加班
        location_type=config.LOCATION_STUDIO,
        location_addr="工作室",
        transport_fee=0,
        employee="張小美",
        is_night=True,
        is_special=False,
        notes="長時間照護，有加班"
    )
    
    # 4. 查看員工清單
    print("\n📊 步驟4: 查看員工清單")
    print("-" * 80)
    system.employee_manager.print_all_employees()
    
    # 5. 查看個別員工的個案記錄
    print("\n🔍 步驟5: 查看王小明的個案記錄")
    print("-" * 80)
    system.case_manager.print_employee_cases("王小明", "2025-12")
    
    # 6. 計算單一員工薪資
    print("\n💰 步驟6: 計算王小明的薪資")
    print("-" * 80)
    system.print_employee_summary("王小明", "2025-12")
    
    # 7. 計算所有員工薪資
    print("\n💵 步驟7: 計算所有員工薪資")
    print("-" * 80)
    system.calculate_all_salaries("2025-12")
    
    # 8. 完成
    print("\n✅ 示範完成！")
    print("="*80)
    print(f"📁 Excel檔案已儲存至: {demo_path}")
    print("📖 您可以開啟Excel檔案查看完整的薪資系統資料")
    print("="*80 + "\n")


if __name__ == "__main__":
    demo()
