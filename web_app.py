import streamlit as st
from datetime import datetime

# 1. 페이지 기본 설정
st.set_page_config(page_title="학교 분실물 센터", page_icon="🔍", layout="wide")

# 2. 데이터 저장소(session_state) 초기화 (파일 대신 사용)
if 'lost_data' not in st.session_state:
    st.session_state['lost_data'] = []

# --- 사이드바 설정 ---
st.sidebar.title("🔐 시스템 접속")
admin_password = st.sidebar.text_input("관리자 암호를 입력하세요", type="password")

# 기본 메뉴
menu_options = ["📝 분실물 등록", "📋 전체 목록 및 검색"]

# 암호 인증 시 통계 메뉴 추가
if admin_password == "school1234":
    menu_options.append("📊 통계 및 관리")
    st.sidebar.success("관리자 인증 성공!")
elif admin_password != "":
    st.sidebar.error("암호가 틀렸습니다.")

menu = st.sidebar.radio("메뉴 선택", menu_options)

# ==========================================
# 메인 화면 로직
# ==========================================
st.title("🔍 학교 분실물 통합 관리 시스템")

# --- 메뉴 1: 분실물 등록 ---
if menu == "📝 분실물 등록":
    st.subheader("새로운 분실물을 등록하세요")
    col1, col2 = st.columns(2)
    with col1:
        cat = st.selectbox("카테고리", ["전자기기", "의류", "학습용품", "귀중품", "기타"])
        name = st.text_input("물건 이름 (예: 검정색 에어팟)")
    with col2:
        loc = st.text_input("습득 장소 (예: 2층 남자화장실)")
        
    if st.button("등록하기"):
        if name and loc:
            # 고유 ID 생성 (피드백 반영)
            new_id = st.session_state['lost_data'][-1]['ID'] + 1 if st.session_state['lost_data'] else 1
            
            new_item = {
                "ID": new_id,
                "카테고리": cat,
                "물건명": name,
                "장소": loc,
                "날짜": datetime.now().strftime("%Y-%m-%d"),
                "상태": "보관중"
            }
            st.session_state['lost_data'].append(new_item)
            st.success(f"✅ 등록 성공! (ID: {new_id})")
        else:
            st.warning("내용을 모두 입력해주세요.")

# --- 메뉴 2: 목록 및 검색 ---
elif menu == "📋 전체 목록 및 검색":
    st.subheader("분실물 찾기")
    keyword = st.text_input("검색어 입력 (물건명, 장소, 카테고리, 날짜 등)")
    
    data = st.session_state['lost_data']
    if not data:
        st.info("등록된 분실물이 없습니다.")
    else:
        # 다중 조건 검색
        filtered = [i for i in data if keyword in str(i.values())] if keyword else data
        if filtered:
            st.table(filtered)
            st.caption(f"총 {len(filtered)}건이 검색되었습니다.")
        else:
            st.warning("검색 결과가 없습니다.")

# --- 메뉴 3: 통계 및 관리 (여기가 핵심!) ---
elif menu == "📊 통계 및 관리":
    st.subheader("📊 실시간 데이터 분석 대시보드")
    data = st.session_state['lost_data']
    
    if not data:
        st.info("통계를 낼 데이터가 없습니다. 먼저 물건을 등록해 주세요.")
    else:
        # [통계 계산]
        total = len(data)
        done = len([i for i in data if i['상태'] == "수령완료"])
        rate = (done / total * 100) if total > 0 else 0
        
        # 1. 상단 핵심 지표 (선생님 피드백 반영)
        st.markdown("#### 💡 주요 현황")
        c1, c2, c3 = st.columns(3)
        c1.metric("📦 총 등록 건수", f"{total}건")
        c2.metric("🤝 주인 찾은 물건", f"{done}건")
        c3.metric("📈 반환 성공률", f"{rate:.1f}%")
        
        st.divider()
        
        # 2. 상세 분석 (카테고리별 / 장소별)
        col_l, col_r = st.columns(2)
        
        with col_l:
            st.markdown("#### 📂 카테고리별 분포")
            cats = {}
            for i in data: cats[i['카테고리']] = cats.get(i['카테고리'], 0) + 1
            st.table([{"항목": k, "개수": v} for k, v in cats.items()])
            
        with col_r:
            st.markdown("#### 📍 장소별 발생 빈도")
            locs = {}
            for i in data: locs[i['장소']] = locs.get(i['장소'], 0) + 1
            for k, v in sorted(locs.items(), key=lambda x: x[1], reverse=True):
                st.write(f"- {k}: **{v}건**")

        st.divider()
        
        # 3. 상태 관리 기능
        st.markdown("#### ✅ 수령 완료 처리")
        target = st.number_input("완료 처리할 ID 입력", min_value=1, step=1)
        if st.button("상태 업데이트"):
            for i in data:
                if i['ID'] == target:
                    i['상태'] = "수령완료"
                    st.success(f"ID {target}번 처리 완료!")
                    st.rerun()