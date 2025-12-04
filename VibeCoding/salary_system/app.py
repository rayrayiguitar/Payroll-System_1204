"""
自動化薪資系統 - Streamlit Web介面
文青風格設計，提供直覺的操作介面
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import sys

# 添加模組路徑
sys.path.insert(0, os.path.dirname(__file__))

from salary_system import SalarySystem, create_salary_system
import config
import utils

# ====================================
# 全域設定與樣式
# ====================================
st.set_page_config(
    page_title="薪資管理系統",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ====================================
# 文青風格CSS樣式（莫蘭迪色系）
# ====================================
st.markdown("""
<style>
    /* 主要配色：莫蘭迪色系+大地色 */
    :root {
        --primary-color: #9D8B7C;      /* 溫暖棕 */
        --secondary-color: #C4B5A0;    /* 淺駝色 */
        --accent-color: #7A9D96;       /* 莫蘭迪綠 */
        --text-color: #5C5552;         /* 深咖啡 */
        --bg-light: #F5F1E8;           /* 米白色 */
        --bg-card: #FFFFFF;            /* 純白 */
    }
    
    /* 整體背景 */
    .stApp {
        background: linear-gradient(135deg, #F5F1E8 0%, #E8E3D8 100%);
    }
    
    /* 側邊欄樣式 - 調整為更深的背景與高對比文字 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #6B5D52 0%, #8B7565 100%);
    }
    
    /* 側邊欄標題顏色 - 使用更亮的白色確保可見 */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    
    /* 側邊欄一般文字顏色 */
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: #F5F1E8 !important;
    }
    
    /* 側邊欄所有div文字（備用） */
    [data-testid="stSidebar"] div,
    section[data-testid="stSidebar"] div {
        color: #F5F1E8 !important;
    }
    
    /* 側邊欄markdown容器 */
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: #F5F1E8 !important;
    }
    
    /* 側邊欄分隔線 */
    [data-testid="stSidebar"] hr {
        background: rgba(245, 241, 232, 0.3) !important;
        border-color: rgba(245, 241, 232, 0.3) !important;
    }
    
    /* 卡片樣式 */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(157, 139, 124, 0.15);
        border-left: 4px solid var(--accent-color);
        margin: 0.5rem 0;
    }
    
    /* 主內容區標題樣式 - 使用深色提高可讀性 */
    .main h1,
    .stMarkdown h1,
    [data-testid="stMarkdownContainer"] h1 {
        color: #5C5552 !important;
        font-family: 'Noto Serif TC', serif;
        font-weight: 600;
        letter-spacing: 2px;
    }
    
    .main h2,
    .stMarkdown h2,
    [data-testid="stMarkdownContainer"] h2 {
        color: #7A6B5D !important;
        font-family: 'Noto Sans TC', sans-serif;
        font-weight: 500;
    }
    
    .main h3,
    .stMarkdown h3,
    [data-testid="stMarkdownContainer"] h3 {
        color: #8B7565 !important;
        font-family: 'Noto Sans TC', sans-serif;
        font-weight: 500;
    }
    
    /* 主內容區所有文字 - 確保深色可讀 */
    .main p,
    .main span,
    .main div,
    .main label,
    .stMarkdown p,
    .stMarkdown span,
    .stMarkdown li,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] span,
    [data-testid="stMarkdownContainer"] li {
        color: #5C5552 !important;
    }
    
    /* 主內容區強調文字 */
    .main strong,
    .main b,
    .stMarkdown strong,
    .stMarkdown b {
        color: #4A4341 !important;
        font-weight: 600;
    }
    
    /* 一般標題樣式（備用） */
    h1 {
        color: #5C5552;
        font-family: 'Noto Serif TC', serif;
        font-weight: 500;
        letter-spacing: 2px;
    }
    
    h2, h3 {
        color: #7A6B5D;
        font-family: 'Noto Sans TC', sans-serif;
    }
    
    /* 一般文字默認顏色 */
    p, span, div, label {
        color: #5C5552;
    }
    
    /* 按鈕樣式 */
    .stButton>button {
        background: linear-gradient(135deg, #9D8B7C 0%, #C4B5A0 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 500;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(157, 139, 124, 0.2);
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(157, 139, 124, 0.3);
    }
    
    /* 輸入框樣式 */
    .stTextInput>div>div>input,
    .stSelectbox>div>div>select,
    .stNumberInput>div>div>input {
        border: 2px solid #E8E3D8;
        border-radius: 8px;
        padding: 0.6rem;
        transition: border-color 0.3s ease;
    }
    
    .stTextInput>div>div>input:focus,
    .stSelectbox>div>div>select:focus,
    .stNumberInput>div>div>input:focus {
        border-color: var(--accent-color);
        box-shadow: 0 0 0 2px rgba(122, 157, 150, 0.1);
    }
    
    /* 表格樣式 */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* 成功訊息 */
    .stSuccess {
        background-color: rgba(122, 157, 150, 0.1);
        border-left: 4px solid var(--accent-color);
        border-radius: 4px;
        padding: 1rem;
    }
    
    /* 資訊卡片 */
    .info-box {
        background: linear-gradient(135deg, rgba(122, 157, 150, 0.1) 0%, rgba(196, 181, 160, 0.1) 100%);
        padding: 1.2rem;
        border-radius: 10px;
        border: 1px solid rgba(122, 157, 150, 0.2);
        margin: 1rem 0;
    }
    
    /* 分隔線 */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent 0%, var(--secondary-color) 50%, transparent 100%);
        margin: 2rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ====================================
# 初始化系統
# ====================================
def init_system():
    """初始化薪資系統"""
    # 使用session_state儲存檔案路徑設定
    if 'excel_path' not in st.session_state:
        # 預設路徑
        st.session_state.excel_path = os.path.join(
            os.path.dirname(__file__), 
            "output", 
            "薪資系統_Streamlit.xlsx"
        )
    
    # 使用session_state的路徑
    return SalarySystem(st.session_state.excel_path)

# ====================================
# 側邊欄導航
# ====================================
def sidebar():
    """側邊欄選單"""
    with st.sidebar:
        st.markdown("## 💼 薪資管理系統")
        st.markdown("---")
        
        page = st.radio(
            "主選單",
            ["🏠 首頁", "👥 員工管理", "📋 個案管理", "💰 薪資計算", "📊 報表分析", "📖 薪資系統使用說明"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        st.markdown("### 📌 系統資訊")
        st.markdown(f"**當前日期**: {datetime.now().strftime('%Y年%m月%d日')}")
        
        # 顯示統計
        system = init_system()
        employees = system.get_employee_list()
        st.markdown(f"**員工人數**: {len(employees)}人")
        
        # Excel檔案路徑設定
        st.markdown("---")
        st.markdown("### 💾 資料儲存設定")
        
        # 顯示當前路徑
        current_path = st.session_state.excel_path
        st.markdown("**當前Excel檔案**:")
        st.code(current_path, language="text")
        
        # 自訂路徑設定
        with st.expander("⚙️ 變更儲存路徑"):
            st.markdown("**選擇儲存方式**:")
            
            path_option = st.radio(
                "路徑選項",
                ["使用預設路徑 (output/)", "自訂完整路徑", "僅變更檔案名稱"],
                label_visibility="collapsed"
            )
            
            new_path = None
            
            if path_option == "使用預設路徑 (output/)":
                filename = st.text_input(
                    "檔案名稱",
                    value="薪資系統_Streamlit.xlsx",
                    key="default_filename"
                )
                new_path = os.path.join(
                    os.path.dirname(__file__),
                    "output",
                    filename
                )
            
            elif path_option == "自訂完整路徑":
                # 實作網頁版檔案瀏覽器
                st.markdown("##### 📂 檔案瀏覽器")
                
                # 初始化瀏覽路徑
                if 'browser_path' not in st.session_state:
                    # 確保是絕對路徑
                    if current_path:
                        abs_path = os.path.abspath(current_path)
                        initial_dir = os.path.dirname(abs_path)
                    else:
                        initial_dir = os.getcwd()
                    
                    # 如果目錄不存在，回退到當前工作目錄
                    if not os.path.exists(initial_dir):
                        initial_dir = os.getcwd()
                        
                    st.session_state.browser_path = initial_dir
                
                current_browser_path = st.session_state.browser_path
                
                # 顯示當前位置
                st.text(f"位置: {current_browser_path}")
                
                # 上一層按鈕
                if st.button("⬆️ 上一層", key="btn_up"):
                    st.session_state.browser_path = os.path.dirname(current_browser_path)
                    st.rerun()
                
                # 列出目錄內容
                try:
                    items = os.listdir(current_browser_path)
                    # 分離資料夾和檔案
                    dirs = [d for d in items if os.path.isdir(os.path.join(current_browser_path, d)) and not d.startswith('.')]
                    files = [f for f in items if f.endswith('.xlsx') and not f.startswith('~$')]
                    
                    dirs.sort()
                    files.sort()
                    
                    # 選擇資料夾
                    selected_dir = st.selectbox(
                        "選擇資料夾進入:", 
                        ["(留在當前目錄)"] + dirs,
                        key="dir_selector"
                    )
                    
                    if selected_dir != "(留在當前目錄)":
                        st.session_state.browser_path = os.path.join(current_browser_path, selected_dir)
                        st.rerun()
                    
                    # 選擇檔案或輸入新檔名
                    st.markdown("---")
                    file_mode = st.radio("檔案操作:", ["選擇現有檔案", "建立新檔案"], horizontal=True)
                    
                    final_path = ""
                    
                    if file_mode == "選擇現有檔案":
                        if files:
                            selected_file = st.selectbox("選擇 Excel 檔案:", files)
                            final_path = os.path.join(current_browser_path, selected_file)
                        else:
                            st.warning("此目錄下沒有 Excel (.xlsx) 檔案")
                    else:
                        new_filename = st.text_input("輸入新檔名:", value="新薪資表.xlsx")
                        if not new_filename.endswith('.xlsx'):
                            new_filename += '.xlsx'
                        final_path = os.path.join(current_browser_path, new_filename)
                    
                    # 顯示預覽路徑
                    st.info(f"預計路徑: {final_path}")
                    new_path = final_path
                    
                except Exception as e:
                    st.error(f"無法讀取目錄: {e}")
                    new_path = current_path
            
            elif path_option == "僅變更檔案名稱":
                current_dir = os.path.dirname(current_path)
                filename = st.text_input(
                    "檔案名稱",
                    value=os.path.basename(current_path),
                    key="custom_filename"
                )
                new_path = os.path.join(current_dir, filename)
            
            # 套用按鈕
            if st.button("✅ 套用新路徑", use_container_width=True):
                if new_path and new_path != current_path:
                    # 確保副檔名正確
                    if not new_path.endswith('.xlsx'):
                        new_path += '.xlsx'
                    
                    # 確保目錄存在
                    new_dir = os.path.dirname(new_path)
                    if new_dir and not os.path.exists(new_dir):
                        try:
                            os.makedirs(new_dir)
                            st.success(f"✅ 已建立目錄: {new_dir}")
                        except Exception as e:
                            st.error(f"❌ 無法建立目錄: {e}")
                            return page
                    
                    # 取得當前系統實例並保存到新路徑
                    try:
                        current_system = init_system()
                        # 更新系統的excel_path
                        current_system.excel_path = new_path
                        # 保存到新路徑（這會將現有數據保存到新位置）
                        current_system.save()
                        
                        # 更新session state
                        st.session_state.excel_path = new_path
                        
                        st.success(f"✅ 已變更儲存路徑並保存數據！")
                        st.info(f"📂 新路徑: {new_path}")
                        st.balloons()
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ 保存到新路徑失敗: {e}")
                        return page
        
        st.markdown("---")
        st.markdown("💡 *資料會即時儲存到上述檔案*")
        
        return page

# ====================================
# 首頁
# ====================================
def page_home():
    """首頁儀表板"""
    st.markdown("# 🏠 歡迎使用薪資管理系統")
    st.markdown("---")
    
    system = init_system()
    employees = system.get_employee_list()
    
    # 統計卡片
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3 style="margin:0; font-size:1rem; color:#7A9D96;">👥 總員工數</h3>
            <h2 style="margin:0.5rem 0 0 0; font-size:2.5rem; color:#9D8B7C;">{}</h2>
        </div>
        """.format(len(employees)), unsafe_allow_html=True)
    
    with col2:
        full_time = len([e for e in employees if e.get(config.COL_EMP_TYPE) == config.EMPLOYEE_TYPE_FULL_TIME])
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="margin:0; font-size:1rem; color:#7A9D96;">💼 正職人數</h3>
            <h2 style="margin:0.5rem 0 0 0; font-size:2.5rem; color:#9D8B7C;">{full_time}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        part_time = len([e for e in employees if e.get(config.COL_EMP_TYPE) == config.EMPLOYEE_TYPE_PART_TIME])
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="margin:0; font-size:1rem; color:#7A9D96;">⏰ 兼職人數</h3>
            <h2 style="margin:0.5rem 0 0 0; font-size:2.5rem; color:#9D8B7C;">{part_time}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        current_month = datetime.now().strftime("%Y-%m")
        cases = system.case_manager.get_all_cases(current_month)
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="margin:0; font-size:1rem; color:#7A9D96;">📋 本月個案</h3>
            <h2 style="margin:0.5rem 0 0 0; font-size:2.5rem; color:#9D8B7C;">{len(cases)}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 員工清單
    st.markdown("### 📖 員工名冊")
    if employees:
        df = pd.DataFrame(employees)
        df = df[[config.COL_EMP_NAME, config.COL_EMP_TYPE, config.COL_EMP_PHONE, config.COL_EMP_EMAIL]]
        df.fillna("無", inplace=True)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("尚未新增員工資料")

# ====================================
# 員工管理頁面
# ====================================
def page_employees():
    """員工管理"""
    st.markdown("# 👥 員工管理")
    st.markdown("---")
    
    system = init_system()
    
    tab1, tab2 = st.tabs(["📋 員工清單", "➕ 新增員工"])
    
    with tab1:
        employees = system.get_employee_list()
        
        if employees:
            st.markdown("### 📊 員工資料表")
            df = pd.DataFrame(employees)
            df.fillna("無", inplace=True)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # 員工統計圖表
            st.markdown("### 📈 員工分布")
            emp_type_counts = df[config.COL_EMP_TYPE].value_counts()
            
            fig = px.pie(
                values=emp_type_counts.values,
                names=emp_type_counts.index,
                title="正職 vs 兼職比例",
                color_discrete_sequence=['#9D8B7C', '#7A9D96']
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#5C5552'),
                title_font=dict(color='#5C5552'),
                legend=dict(font=dict(color='#5C5552'))
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📭 目前沒有員工資料，請先新增員工")
        
        # 編輯員工功能
        if employees:
            st.markdown("---")
            with st.expander("✏️ 編輯員工資料"):
                emp_names = [e[config.COL_EMP_NAME] for e in employees]
                selected_emp_name = st.selectbox("選擇要編輯的員工", emp_names, key="edit_emp_select")
                
                if selected_emp_name:
                    emp_data = system.employee_manager.get_employee_by_name(selected_emp_name)
                    
                    with st.form("edit_employee_form"):
                        st.markdown(f"**編輯員工：{selected_emp_name}**")
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            new_emp_type = st.selectbox("員工身份", config.EMPLOYEE_TYPES, 
                                                       index=config.EMPLOYEE_TYPES.index(emp_data[config.COL_EMP_TYPE]))
                            new_phone = st.text_input("聯絡電話", value=emp_data.get(config.COL_EMP_PHONE) or "")
                        
                        with col2:
                            new_email = st.text_input("Email", value=emp_data.get(config.COL_EMP_EMAIL) or "")
                            new_notes = st.text_area("備註", value=emp_data.get(config.COL_EMP_NOTES) or "")
                        
                        if st.form_submit_button("✅ 儲存修改", use_container_width=True):
                            success = system.employee_manager.update_employee(
                                selected_emp_name,
                                emp_type=new_emp_type,
                                phone=new_phone,
                                email=new_email,
                                notes=new_notes
                            )
                            if success:
                                system.save()
                                st.success(f"✅ 已更新員工：{selected_emp_name}")
                                st.balloons()
                                st.rerun()
            
            # 刪除員工功能
            with st.expander("🗑️ 刪除員工"):
                st.warning("⚠️ 注意：刪除員工後無法復原，且該員工的所有個案記錄仍會保留！")
                del_emp_name = st.selectbox("選擇要刪除的員工", emp_names, key="del_emp_select")
                
                if st.button(f"確認刪除 {del_emp_name}", type="primary"):
                    success = system.employee_manager.delete_employee(del_emp_name)
                    if success:
                        system.save()
                        st.success(f"✅ 已刪除員工：{del_emp_name}")
                        st.balloons()
                        st.rerun()
    
    with tab2:
        st.markdown("### ✏️ 新增員工資料")
        
        with st.form("add_employee_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("👤 員工姓名 *", placeholder="請輸入姓名")
                emp_type = st.selectbox("💼 員工身份 *", config.EMPLOYEE_TYPES)
                phone = st.text_input("📱 聯絡電話", placeholder="0912-345-678")
            
            with col2:
                email = st.text_input("📧 Email", placeholder="example@email.com")
                notes = st.text_area("📝 備註", placeholder="其他資訊...")
            
            submitted = st.form_submit_button("✅ 新增員工", use_container_width=True)
            
            if submitted:
                if not name:
                    st.error("❌ 請輸入員工姓名")
                else:
                    success = system.add_employee(name, emp_type, phone, email, notes)
                    if success:
                        st.success(f"✅ 成功新增員工：{name}")
                        st.balloons()
                        st.rerun()

# ====================================
# 個案管理頁面
# ====================================
def page_cases():
    """個案管理"""
    st.markdown("# 📋 個案管理")
    st.markdown("---")
    
    system = init_system()
    
    tab1, tab2 = st.tabs(["📊 個案清單", "➕ 新增個案"])
    
    with tab1:
        st.markdown("### 🔍 篩選條件")
        col1, col2 = st.columns(2)
        
        with col1:
            employees = system.get_employee_list()
            employee_names = ["全部"] + [e[config.COL_EMP_NAME] for e in employees]
            selected_employee = st.selectbox("選擇員工", employee_names)
        
        with col2:
            # 獲取所有個案的月份選項
            all_cases = system.case_manager.get_all_cases()
            months = sorted(set([str(c.get(config.COL_CASE_DATE, ''))[:7] for c in all_cases if c.get(config.COL_CASE_DATE)]), reverse=True)
            if not months:
                months = [datetime.now().strftime("%Y-%m")]
            selected_month = st.selectbox("月份篩選", months, index=0)
        
        # 獲取個案
        if selected_employee == "全部":
            cases = system.case_manager.get_all_cases(selected_month)
        else:
            cases = system.case_manager.get_cases_by_employee(selected_employee, selected_month)
        
        if cases:
            st.markdown(f"### 📋 個案清單 ({len(cases)}筆)")
            df = pd.DataFrame(cases)
            
            # 計算工作時數
            def calculate_hours_display(time_str):
                try:
                    if not time_str or not isinstance(time_str, str):
                        return "無"
                    start, end = utils.parse_time_range(time_str)
                    hours = utils.calculate_hours(start, end)
                    return f"{hours} 小時"
                except:
                    return "無"
            
            # 新增工作時數欄位
            if config.COL_CASE_TIME in df.columns:
                df['工作時數'] = df[config.COL_CASE_TIME].apply(calculate_hours_display)
            
            # 調整欄位順序，讓ID在最前面，工作時數在服務時間後面
            cols = [config.COL_CASE_ID] + [c for c in df.columns if c != config.COL_CASE_ID and c != '工作時數']
            
            # 插入工作時數欄位到服務時間後面
            if config.COL_CASE_TIME in cols:
                time_idx = cols.index(config.COL_CASE_TIME)
                cols.insert(time_idx + 1, '工作時數')
            else:
                cols.append('工作時數')
            
            df = df[cols]
            df.fillna("無", inplace=True)
            
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # 刪除功能
            st.markdown("---")
            with st.expander("🗑️ 刪除個案記錄"):
                st.warning("⚠️ 注意：刪除後無法復原！")
                
                # 製作選項清單：ID - 日期 - 個案名稱
                delete_options = {
                    f"{c[config.COL_CASE_ID]} | {c[config.COL_CASE_DATE]} | {c[config.COL_CASE_NAME]}": c[config.COL_CASE_ID]
                    for c in cases
                }
                
                selected_options = st.multiselect(
                    "選擇要刪除的個案（可多選）",
                    options=list(delete_options.keys()),
                    key="delete_case_select"
                )
                
                if selected_options and st.button(f"確認刪除 {len(selected_options)} 筆記錄", type="primary"):
                    success_count = 0
                    fail_count = 0
                    
                    # 進度條
                    progress_bar = st.progress(0)
                    
                    for i, option in enumerate(selected_options):
                        case_id_to_delete = delete_options[option]
                        if system.delete_case(case_id_to_delete):
                            success_count += 1
                        else:
                            fail_count += 1
                        progress_bar.progress((i + 1) / len(selected_options))
                        
                    if success_count > 0:
                        st.success(f"✅ 成功刪除 {success_count} 筆個案")
                        st.balloons()
                    if fail_count > 0:
                        st.error(f"❌ 刪除失敗 {fail_count} 筆")
                    
                    if success_count > 0:
                        st.rerun()
            
            # 編輯個案功能
            st.markdown("---")
            with st.expander("✏️ 編輯個案資料"):
                # 製作選項清單：ID - 日期 - 個案名稱
                edit_options = {
                    f"{c[config.COL_CASE_ID]} | {c[config.COL_CASE_DATE]} | {c[config.COL_CASE_NAME]}": c
                    for c in cases
                }
                
                selected_case_option = st.selectbox(
                    "選擇要編輯的個案",
                    options=list(edit_options.keys()),
                    key="edit_case_select"
                )
                
                if selected_case_option:
                    case_data = edit_options[selected_case_option]
                    
                    with st.form("edit_case_form"):
                        st.markdown(f"**編輯個案：{case_data[config.COL_CASE_ID]}**")
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            edit_date = st.date_input("日期", value=pd.to_datetime(case_data[config.COL_CASE_DATE]))
                            edit_case_name = st.text_input("個案名稱", value=case_data[config.COL_CASE_NAME])
                            edit_age = st.number_input("年齡", min_value=0, max_value=150, 
                                                       value=int(case_data.get(config.COL_CASE_AGE) or 0))
                            
                            # 解析時間
                            try:
                                time_str = case_data.get(config.COL_CASE_TIME, "09:00-17:00")
                                start_str, end_str = time_str.split("-")
                                start_t = datetime.strptime(start_str.strip(), "%H:%M").time()
                                end_t = datetime.strptime(end_str.strip(), "%H:%M").time()
                            except:
                                start_t = datetime.strptime("09:00", "%H:%M").time()
                                end_t = datetime.strptime("17:00", "%H:%M").time()
                            
                            st.markdown("服務時間")
                            t_col1, t_col2 = st.columns(2)
                            with t_col1:
                                edit_start_time = st.time_input("開始", value=start_t, key="edit_start")
                            with t_col2:
                                edit_end_time = st.time_input("結束", value=end_t, key="edit_end")
                            
                            edit_location_type = st.selectbox("地點類型", config.LOCATION_TYPES,
                                                             index=config.LOCATION_TYPES.index(case_data[config.COL_CASE_LOCATION_TYPE]) if case_data[config.COL_CASE_LOCATION_TYPE] in config.LOCATION_TYPES else 0)
                            edit_location_addr = st.text_input("地點地址", value=case_data.get(config.COL_CASE_LOCATION_ADDR) or "")
                        
                        with col2:
                            edit_transport_fee = st.number_input("車馬費", min_value=0.0, 
                                                                value=float(case_data.get(config.COL_CASE_TRANSPORT_FEE) or 0), step=50.0)
                            edit_employee = st.selectbox("接案人", employee_names,
                                                        index=employee_names.index(case_data[config.COL_CASE_EMPLOYEE]) if case_data[config.COL_CASE_EMPLOYEE] in employee_names else 0)
                            edit_is_special = st.checkbox("是否特照", value=case_data.get(config.COL_CASE_IS_SPECIAL) == "是")
                            edit_notes = st.text_area("備註", value=case_data.get(config.COL_CASE_NOTES) or "")
                        
                        if st.form_submit_button("✅ 儲存修改", use_container_width=True):
                            # 先刪除舊記錄
                            if system.delete_case(case_data[config.COL_CASE_ID]):
                                # 新增更新後的記錄
                                edit_service_time = f"{edit_start_time.strftime('%H:%M')}-{edit_end_time.strftime('%H:%M')}"
                                success = system.add_case(
                                    edit_date.strftime("%Y-%m-%d"),
                                    edit_case_name,
                                    edit_age,
                                    edit_service_time,
                                    edit_location_type,
                                    edit_location_addr,
                                    edit_transport_fee,
                                    edit_employee,
                                    edit_is_special,
                                    edit_notes
                                )
                                if success:
                                    st.success(f"✅ 已更新個案：{edit_case_name}")
                                    st.balloons()
                                    st.rerun()
        else:
            st.info("📭 目前沒有符合條件的個案記錄")
    
    with tab2:
        st.markdown("### ✏️ 新增個案記錄")
        
        employees = system.get_employee_list()
        if not employees:
            st.warning("⚠️ 請先新增員工資料後再新增個案")
            return
        
        employee_names = [e[config.COL_EMP_NAME] for e in employees]
        
        with st.form("add_case_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                date = st.date_input("📅 日期", value=datetime.now())
                case_name = st.text_input("👤 個案名稱 *", placeholder="林奶奶")
                age = st.number_input("🎂 年齡", min_value=0, max_value=150, value=70)
                
                # 修改為時間選擇器
                st.markdown("⏰ **服務時間 ***")
                t_col1, t_col2 = st.columns(2)
                with t_col1:
                    start_time = st.time_input("開始", value=datetime.strptime("09:00", "%H:%M").time())
                with t_col2:
                    end_time = st.time_input("結束", value=datetime.strptime("17:00", "%H:%M").time())
                
                # 移除時數計算顯示（效能優化）

                location_type = st.selectbox("📍 地點類型", config.LOCATION_TYPES)
                location_addr = st.text_input("🏠 地點地址", placeholder="台北市大安區")
            
            with col2:
                transport_fee = st.number_input("🚗 車馬費", min_value=0.0, value=0.0, step=50.0)
                employee = st.selectbox("👨‍⚕️ 接案人", employee_names)
                is_special = st.checkbox("⭐ 是否特照")
                notes = st.text_area("📝 備註", placeholder="特殊注意事項...")
            
            submitted = st.form_submit_button("✅ 新增個案", use_container_width=True)
            
            if submitted:
                if not case_name:
                    st.error("❌ 請填寫必填欄位（個案名稱）")
                else:
                    # 組合時間字串
                    service_time = f"{start_time.strftime('%H:%M')}-{end_time.strftime('%H:%M')}"
                    
                    date_str = date.strftime("%Y-%m-%d")
                    success = system.add_case(
                        date_str, case_name, age, service_time,
                        location_type, location_addr, transport_fee,
                        employee, is_special, notes
                    )
                    if success:
                        st.success(f"✅ 成功新增個案：{case_name}")
                        st.balloons()
                        st.rerun()

# ====================================
# 薪資計算頁面
# ====================================
def page_salary():
    """薪資計算"""
    st.markdown("# 💰 薪資計算")
    st.markdown("---")
    
    system = init_system()
    
    # 薪資規則速查卡 (方案C)
    with st.expander("📋 薪資計算規則速查 (點擊展開)", expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown("**基本時薪**")
            st.markdown("- 底薪: $175/hr")
            st.markdown("- 行政/上課: $35/hr")
        with col2:
            st.markdown("**地點加給**")
            st.markdown("- 到府: +$90/hr")
            st.markdown("- 工作室: +$70/hr")
            st.markdown("- 雙寶工作室: +$180/hr")
            st.markdown("- 雙寶到府: +$180/hr")
        with col3:
            st.markdown("**津貼**")
            st.markdown("- 夜間: +$20/hr")
            st.markdown("- 特照: +$20/hr")
        with col4:
            st.markdown("**其他**")
            st.markdown("- 加班: 時薪×1.34 (>12hr)")
            st.markdown("- 伙食: $100/$200")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        # 獲取所有薪資記錄的月份選項
        all_cases = system.case_manager.get_all_cases()
        months = sorted(set([str(c.get(config.COL_CASE_DATE, ''))[:7] for c in all_cases if c.get(config.COL_CASE_DATE)]), reverse=True)
        if not months:
            months = [datetime.now().strftime("%Y-%m")]
        month = st.selectbox("📅 計算月份", months, index=0)
        
        if st.button("🧮 計算薪資並顯示結果", use_container_width=True):
            with st.spinner("計算中..."):
                # 只在畫面上顯示，不存檔
                st.success("✅ 薪資已計算，請查看下方結果")
    
    with col2:
        st.markdown("### 📊 薪資總覽")
        
        # 獲取所有員工
        employees = system.get_employee_list()
        
        # 重新計算一次以獲取詳細資訊（包含 _cases 等隱藏欄位）
        # 注意：這裡我們直接調用計算邏輯來獲取詳細資訊，而不只是讀取Excel
        # 這樣可以確保我們拿到 _cases 和 _daily_hours
        
        if not employees:
            st.info("📭 尚無員工資料")
            return

        total_payout = 0
        
        # 顯示每個員工的薪資條
        for emp in employees:
            emp_name = emp[config.COL_EMP_NAME]
            emp_type = emp[config.COL_EMP_TYPE]
            
            # 計算該員工薪資（獲取詳細資訊）
            salary_detail = system.salary_calculator.calculate_employee_salary(emp_name, emp_type, month)
            
            total_salary = salary_detail.get(config.COL_SAL_TOTAL, 0)
            total_hours = salary_detail.get(config.COL_SAL_TOTAL_HOURS, 0)
            total_payout += total_salary
            
            # 摘要標題
            summary_text = f"**{emp_name}** ({emp_type}) | 總時數: {total_hours}hr | **總薪資: ${total_salary:,.0f}**"
            
            # 展開式明細 (方案A)
            with st.expander(summary_text):
                # 1. 詳細計算過程
                st.markdown("#### 📝 薪資計算明細")
                
                # 準備數據顯示
                calc_rows = []
                
                # 底薪
                base_pay = salary_detail.get(config.COL_SAL_BASE_PAY, 0)
                if base_pay > 0:
                    hours = salary_detail.get(config.COL_SAL_BASE_HOURS, 0)
                    rate = salary_detail.get(config.COL_SAL_BASE_RATE, 0)
                    calc_rows.append(["底薪", f"{hours} hr", f"${rate}/hr", f"${base_pay:,.0f}"])
                
                # 地點加給
                loc_pay = salary_detail.get(config.COL_SAL_LOCATION_ALLOWANCE, 0)
                if loc_pay > 0:
                    hours = salary_detail.get(config.COL_SAL_LOCATION_HOURS, 0)
                    rate = salary_detail.get(config.COL_SAL_LOCATION_RATE, 0)
                    loc_type = salary_detail.get(config.COL_SAL_LOCATION_TYPE, "")
                    calc_rows.append([f"地點加給 ({loc_type})", f"{hours} hr", f"${rate:,.0f}/hr", f"${loc_pay:,.0f}"])
                
                # 夜間津貼
                night_pay = salary_detail.get(config.COL_SAL_NIGHT_ALLOWANCE, 0)
                if night_pay > 0:
                    hours = salary_detail.get(config.COL_SAL_NIGHT_HOURS, 0)
                    rate = salary_detail.get(config.COL_SAL_NIGHT_RATE, 0)
                    calc_rows.append(["夜間津貼", f"{hours} hr", f"${rate}/hr", f"${night_pay:,.0f}"])
                
                # 特照津貼
                special_pay = salary_detail.get(config.COL_SAL_SPECIAL_ALLOWANCE, 0)
                if special_pay > 0:
                    hours = salary_detail.get(config.COL_SAL_SPECIAL_HOURS, 0)
                    rate = salary_detail.get(config.COL_SAL_SPECIAL_RATE, 0)
                    calc_rows.append(["特照津貼", f"{hours} hr", f"${rate}/hr", f"${special_pay:,.0f}"])
                
                # 加班費
                overtime_pay = salary_detail.get(config.COL_SAL_OVERTIME_PAY, 0)
                if overtime_pay > 0:
                    hours = salary_detail.get(config.COL_SAL_OVERTIME_HOURS, 0)
                    rate = salary_detail.get(config.COL_SAL_OVERTIME_AVG_RATE, 0)
                    calc_rows.append(["加班費", f"{hours} hr", f"${rate:,.0f} × 0.34", f"${overtime_pay:,.0f}"])
                
                # 行政/上課
                admin_pay = salary_detail.get(config.COL_SAL_ADMIN_PAY, 0)
                if admin_pay > 0:
                    hours = salary_detail.get(config.COL_SAL_ADMIN_HOURS, 0)
                    calc_rows.append(["行政/上課", f"{hours} hr", f"$35/hr", f"${admin_pay:,.0f}"])

                # 伙食費
                meal_pay = salary_detail.get(config.COL_SAL_MEAL_ALLOWANCE, 0)
                if meal_pay > 0:
                    count = salary_detail.get(config.COL_SAL_MEAL_COUNT, 0)
                    calc_rows.append(["伙食費", f"{count} 餐", "-", f"${meal_pay:,.0f}"])
                
                # 車馬費
                transport = salary_detail.get(config.COL_SAL_TRANSPORT_FEE, 0)
                if transport > 0:
                    calc_rows.append(["車馬費", "-", "-", f"${transport:,.0f}"])

                # 顯示表格
                if calc_rows:
                    df_calc = pd.DataFrame(calc_rows, columns=["項目", "數量/時數", "單價/倍率", "金額"])
                    st.dataframe(df_calc, use_container_width=True, hide_index=True)
                    st.markdown(f"**總計: ${total_salary:,.0f}**")
                else:
                    st.info("本月無薪資產出")

                # 2. 個案列表 (方案中的個案列表)
                cases = salary_detail.get('_cases', [])
                if cases:
                    st.markdown("#### 📋 個案記錄列表")
                    case_data = []
                    for c in cases:
                        case_data.append({
                            "日期": c.get(config.COL_CASE_DATE),
                            "個案": c.get(config.COL_CASE_NAME),
                            "時間": c.get(config.COL_CASE_TIME),
                            "地點": c.get(config.COL_CASE_LOCATION_TYPE),
                            "夜間": "是" if c.get(config.COL_CASE_IS_NIGHT) == "是" else "-",
                            "特照": "是" if c.get(config.COL_CASE_IS_SPECIAL) == "是" else "-"
                        })
                    st.dataframe(pd.DataFrame(case_data), use_container_width=True, hide_index=True)
                else:
                    st.markdown("*(無個案記錄)*")
        
        if total_payout > 0:
            st.markdown("---")
            st.markdown(f"### 💵 本月總支出: ${total_payout:,.0f}")
            
            # 儲存薪資到Excel按鈕
            if st.button("💾 儲存薪資到Excel", use_container_width=True):
                try:
                    system.calculate_all_salaries(month)
                    st.success(f"✅ 已儲存 {month} 薪資到 Excel！")
                    st.balloons()
                except Exception as e:
                    st.error(f"❌ 儲存失敗：{e}")
        else:
            st.info("📭 本月尚無薪資資料")

# ====================================
# 報表分析頁面
# ====================================
def page_reports():
    """報表分析"""
    st.markdown("# 📊 報表分析")
    st.markdown("---")
    
    system = init_system()
    
    # 獲取所有個案的月份選項
    all_cases = system.case_manager.get_all_cases()
    months = sorted(set([str(c.get(config.COL_CASE_DATE, ''))[:7] for c in all_cases if c.get(config.COL_CASE_DATE)]), reverse=True)
    if not months:
        months = [datetime.now().strftime("%Y-%m")]
    month = st.selectbox("📅 分析月份", months, index=0)
    
    cases = system.case_manager.get_all_cases(month)
    
    if cases:
        df = pd.DataFrame(cases)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📍 地點類型分布")
            location_counts = df[config.COL_CASE_LOCATION_TYPE].value_counts()
            fig1 = px.pie(
                values=location_counts.values,
                names=location_counts.index,
                title="地點類型分布",
                color_discrete_sequence=['#9D8B7C', '#C4B5A0', '#7A9D96', '#A7C4BC', '#D4C5B9']
            )
            fig1.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#5C5552'),
                title_font=dict(color='#5C5552', size=16),
                legend=dict(font=dict(color='#5C5552'))
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            st.markdown("### 👥 員工接案數")
            employee_counts = df[config.COL_CASE_EMPLOYEE].value_counts()
            fig2 = px.bar(
                x=employee_counts.index,
                y=employee_counts.values,
                title="員工接案數",
                labels={'x': '員工', 'y': '個案數'},
                color_discrete_sequence=['#9D8B7C']
            )
            fig2.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#5C5552'),
                title_font=dict(color='#5C5552', size=16),
                xaxis=dict(tickfont=dict(color='#5C5552'), title_font=dict(color='#5C5552')),
                yaxis=dict(tickfont=dict(color='#5C5552'), title_font=dict(color='#5C5552')),
                showlegend=False
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        # 詳細資料表（空值顯示為「無」）
        st.markdown("### 📋 詳細個案資料")
        df_display = df.fillna("無")
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # 下載功能
        csv = df.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label="📥 下載CSV報表",
            data=csv,
            file_name=f"個案報表_{month}.csv",
            mime="text/csv"
        )
    else:
        st.info("📭 本月份尚無個案資料")

# ====================================
# 使用說明頁面
# ====================================
def page_guide():
    """使用說明"""
    st.markdown("# 📖 薪資系統使用說明")
    st.markdown("---")
    
    # 歡迎訊息
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(122, 157, 150, 0.1) 0%, rgba(196, 181, 160, 0.1) 100%); 
                padding: 1.5rem; border-radius: 12px; border-left: 4px solid #7A9D96; margin: 1rem 0;">
        <h3 style="color: #7A6B5D; margin-top: 0;">👋 歡迎使用自動化薪資管理系統</h3>
        <p style="color: #5C5552; margin-bottom: 0;">
        本系統幫助您輕鬆管理員工資料、記錄個案、自動計算薪資。
        跟著以下步驟，三分鐘快速上手！
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # 快速開始
    st.markdown("## 🚀 快速開始（三步驟）")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="background: white; padding: 1.5rem; border-radius: 12px; 
                    box-shadow: 0 2px 8px rgba(157, 139, 124, 0.15); height: 100%;">
            <h3 style="color: #9D8B7C; text-align: center;">步驟 1</h3>
            <h4 style="color: #7A9D96; text-align: center;">👥 新增員工</h4>
            <p style="color: #5C5552; text-align: center;">
            前往「員工管理」<br/>
            新增正職或兼職員工
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background: white; padding: 1.5rem; border-radius: 12px; 
                    box-shadow: 0 2px 8px rgba(157, 139, 124, 0.15); height: 100%;">
            <h3 style="color: #9D8B7C; text-align: center;">步驟 2</h3>
            <h4 style="color: #7A9D96; text-align: center;">📋 記錄個案</h4>
            <p style="color: #5C5552; text-align: center;">
            前往「個案管理」<br/>
            每日記錄員工接案
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="background: white; padding: 1.5rem; border-radius: 12px; 
                    box-shadow: 0 2px 8px rgba(157, 139, 124, 0.15); height: 100%;">
            <h3 style="color: #9D8B7C; text-align: center;">步驟 3</h3>
            <h4 style="color: #7A9D96; text-align: center;">💰 計算薪資</h4>
            <p style="color: #5C5552; text-align: center;">
            前往「薪資計算」<br/>
            月底一鍵算出薪資
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 功能介紹
    st.markdown("## 📱 功能頁面介紹")
    
    tabs = st.tabs(["🏠 首頁", "👥 員工管理", "📋 個案管理", "💰 薪資計算", "📊 報表分析"])
    
    with tabs[0]:
        st.markdown("""
        ### 首頁儀表板
        
        **功能**：
        - 📊 即時統計：總員工數、正職/兼職人數、本月個案數
        - 📖 員工名冊一覽
        - 🎯 快速掌握系統狀態
        
        **適合**：每天開啟時查看整體概況
        """)
    
    with tabs[1]:
        st.markdown("""
        ### 員工管理
        
        **功能**：
        - ➕ 新增員工（姓名、身份、電話、Email）
        - ✏️ 編輯員工資料（身份、聯絡資訊、備註）
        - 🗑️ 刪除員工記錄
        - 📊 查看員工清單與統計圖表
        
        **操作提示**：
        1. 點選「➕ 新增員工」分頁
        2. 填寫必填欄位（姓名、身份）
        3. 點擊「✅ 新增員工」
        4. 看到氣球動畫表示成功！
        
        **編輯/刪除**：
        - 在員工清單分頁下方有「編輯員工」和「刪除員工」功能
        - 編輯：選擇員工 → 修改資料 → 儲存
        - 刪除：選擇員工 → 確認刪除（注意：無法復原）
        """)
    
    with tabs[2]:
        st.markdown("""
        ### 個案管理
        
        **功能**：
        - ➕ 記錄每日個案（個案名稱、時間、地點等）
        - ✏️ 編輯個案資料（修改日期、時間、地點等）
        - 🗑️ 刪除個案記錄（支援多選批量刪除）
        - 🔍 按員工、月份篩選個案（下拉式選單）
        - 📊 查看個案清單與工作時數
        
        **重要欄位說明**：
        - **服務時間**：用時間選擇器設定開始/結束時間
        - **地點類型**：到府/工作室/雙寶工作室/雙寶到府/行政班/上課
        - **夜間津貼**：系統自動計算20:00-08:00重疊時數，+$20/hr
        - **特照**：勾選後會加計特照津貼 +$20/hr
        - **車馬費**：直接輸入金額即可
        
        **操作提示**：
        - 先在「員工管理」新增員工，才能在這裡選擇接案人
        - 編輯/刪除功能在個案清單分頁下方的折疊選單中
        """)
    
    with tabs[3]:
        st.markdown("""
        ### 薪資計算
        
        **功能**：
        - 🧮 計算薪資並即時顯示結果
        - 💾 儲存薪資到Excel
        - 📊 查看薪資總覽表
        - 📈 視覺化薪資分析圖表
        
        **操作步驟**：
        1. 選擇計算月份（下拉式選單顯示現有記錄月份）
        2. 點擊「🧮 計算薪資並顯示結果」查看結果
        3. 確認無誤後，點擊「💾 儲存薪資到Excel」保存結果
        
        **重要特色**：
        - **自動夜間計算**：系統自動計算20:00-08:00重疊時數
        - **同日底薪合併**：同一天多個案底薪按實際時段計算，避免重複
        - **詳細資訊**：顯示每個員工的詳細薪資計算和個案列表
        """)
    
    with tabs[4]:
        st.markdown("""
        ### 報表分析
        
        **功能**：
        - 📍 地點類型分布（圓餅圖）
        - 👥 員工接案數統計（長條圖）
        - 📋 詳細個案資料表
        - 📥 下載CSV報表
        
        **使用場景**：
        - 月底分析員工工作狀況
        - 了解服務類型分布
        - 匯出資料給財務部門
        """)

# ====================================
# 主程式
# ====================================
def main():
    """Main function"""
    page = sidebar()
    
    if page == "🏠 首頁":
        page_home()
    elif page == "👥 員工管理":
        page_employees()
    elif page == "📋 個案管理":
        page_cases()
    elif page == "💰 薪資計算":
        page_salary()
    elif page == "📊 報表分析":
        page_reports()
    elif page == "📖 薪資系統使用說明":
        page_guide()

if __name__ == "__main__":
    main()
