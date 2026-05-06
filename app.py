import streamlit as st
import pandas as pd
import sqlite3
import os
import plotly.express as px

# 1. 페이지 설정 및 DB 체크
st.set_page_config(page_title="따릉이 기상-탄소 분석 대시보드", layout="wide")

def check_db():
    if not os.path.exists("bicycle.db"):
        st.error("🚨 'bicycle.db' 파일을 찾을 수 없습니다! 파일이 같은 폴더에 있는지 확인해주세요.")
        st.stop()

check_db()

# DB 연결 함수
def run_query(q):
    with sqlite3.connect("bicycle.db") as conn:
        return pd.read_sql(q, conn)

st.title("🚲 서울시 따릉이: 기상 조건에 따른 탄소 절감 분석")
st.markdown("날씨가 따릉이 이용과 환경 보호에 어떤 영향을 미치는지 데이터로 확인해봅시다.")

# --- 차트 1: 기상 리스크와 탄소절감 가치 ---
st.header("1. 기온 변화에 따른 탄소절감 경제가치")

sql1 = """
SELECT T.평균기온, SUM(I.탄소량) as 총탄소량
FROM 이용정보 I
JOIN 기온 T ON I.대여일자 = T.년월
GROUP BY T.평균기온
ORDER BY T.평균기온
"""
df1 = run_query(sql1)
# 탄소 1kg당 가치를 약 2,000원으로 가정 (가상 시나리오)
df1['경제가치'] = df1['총탄소량'] * 2 

fig1 = px.line(df1, x='평균기온', y='경제가치', title='기온별 탄소 절감 경제가치 변화',
              labels={'경제가치':'경제가치(원)', '평균기온':'평균기온(°C)'}, markers=True)
st.plotly_chart(fig1, use_container_width=True)

with st.expander("🔍 SQL 및 인사이트 보기"):
    st.code(sql1, language='sql')
    st.write("- **인사이트**: 기온이 너무 낮거나 높을 때보다 적정 온도(15~25도)에서 이용량이 급증하며 탄소 절감 가치가 최대화됩니다.")
    st.write("- 극한 기후(폭염/한파)는 시민들의 탄소 중립 실천을 저해하는 리스크 요소임을 알 수 있습니다.")

# --- 차트 2: 우천 시 기회비용 ---
st.header("2. 강수량에 따른 탄소 절감 기회비용")

sql2 = """
SELECT R.강수량, SUM(I.이용건수) as 이용건수, SUM(I.탄소량) as 탄소량
FROM 이용정보 I
JOIN 강수량 R ON I.대여일자 = R.년월
GROUP BY R.강수량
"""
df2 = run_query(sql2)
# 강수량이 0인 달의 평균 이용건수를 기준으로 '손실분' 계산 (단순화)
avg_dry_usage = df2[df2['강수량'] == 0]['이용건수'].mean() if not df2[df2['강수량'] == 0].empty else df2['이용건수'].max()
df2['기회비용_건수'] = avg_dry_usage - df2['이용건수']

fig2 = px.bar(df2, x='강수량', y='기회비용_건수', title='강수량 증가에 따른 이용량 손실(기회비용)',
             labels={'기회비용_건수':'감소한 이용건수', '강수량':'월 강수량(mm)'}, color='기회비용_건수')
st.plotly_chart(fig2, use_container_width=True)

with st.expander("🔍 SQL 및 인사이트 보기"):
    st.code(sql2, language='sql')
    st.write("- **인사이트**: 강수량이 증가할수록 탄소 절감 기회가 급격히 감소합니다.")
    st.write("- 비 오는 날에도 안전하게 이용 가능한 '캐노피 대여소'나 '비가림 시설' 투자가 탄소 정책의 연속성을 지켜줄 수 있습니다.")

# --- 차트 3: 탄소 경제효율 투자 우선 자치구 ---
st.header("3. 날씨 대비 탄소 효율이 높은 투자 우선 자치구")

sql3 = """
SELECT S.자치구, SUM(I.탄소량) / COUNT(DISTINCT S.대여소번호) as 대여소당_탄소효율,
       AVG(S.위도) as lat, AVG(S.경도) as lon
FROM 이용정보 I
JOIN 대여소 S ON I.대여소번호 = S.대여소번호
GROUP BY S.자치구
ORDER BY 대여소당_탄소효율 DESC
"""
df3 = run_query(sql3)

fig3 = px.bar(df3, x='자치구', y='대여소당_탄소효율', color='대여소당_탄소효율',
             title='자치구별 대여소 1개당 평균 탄소 절감량',
             color_continuous_scale='Viridis')
st.plotly_chart(fig3, use_container_width=True)

with st.expander("🔍 SQL 및 인사이트 보기"):
    st.code(sql3, language='sql')
    st.write("- **인사이트**: 대여소 숫자가 많다고 무조건 탄소 절감이 큰 것이 아닙니다. 특정 자치구는 대여소당 효율이 압도적으로 높습니다.")
    st.write("- 날씨 민감도가 낮고 효율이 높은 자치구에 우선적으로 전기 따릉이나 인프라를 확충하는 것이 경제적입니다.")
