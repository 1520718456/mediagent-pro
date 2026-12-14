import os,requests,streamlit as st
API=os.getenv("API_URL","http://localhost:8000")
st.set_page_config(page_title="MediAgent Pro",page_icon="🩺",layout="wide")
st.title("🩺 MediAgent Pro")
st.caption("医生工作助手 · 病历草稿 + 医保政策检索")
st.warning("演示系统，不可替代医生判断或医保经办机构解释。请勿输入姓名、身份证号、联系方式、住院号等可识别信息。")
note_tab,policy_tab,about_tab=st.tabs(["📝 智能病历","🏛️ 医保政策查询","ℹ️ 项目说明"])
with note_tab:
    kind=st.selectbox("病历类型",["门诊病历","住院入院记录","出院小结"])
    mapping={"门诊病历":"outpatient","住院入院记录":"inpatient","出院小结":"discharge"}
    a,b=st.columns(2)
    with a:
        age=st.text_input("年龄"); sex=st.text_input("性别")
        chief=st.text_area("主诉"); hpi=st.text_area("现病史")
        history=st.text_area("既往史"); meds=st.text_area("用药史 / 出院带药")
        allergy=st.text_area("过敏史"); family=st.text_area("家族史")
        social=st.text_area("个人史 / 社会史")
    with b:
        vitals=st.text_area("生命体征（医生录入）")
        exam=st.text_area("体格检查（医生录入）")
        tests=st.text_area("辅助检查")
        assessment=st.text_area("诊断 / 出院诊断（医生确认）")
        plan=st.text_area("诊疗计划（医生确认）")
        course=st.text_area("住院诊疗经过"); condition=st.text_area("出院情况")
        follow=st.text_area("随访计划")
    if st.button("生成病历草稿",type="primary"):
        payload={"note_type":mapping[kind],"patient_context":{"年龄":age,"性别":sex},
          "chief_complaint":chief,"present_illness":hpi,"past_history":history,
          "medication_history":meds,"allergy_history":allergy,"family_history":family,
          "social_history":social,"vitals":vitals,"physical_exam":exam,"tests":tests,
          "assessment":assessment,"plan":plan,"hospital_course":course,
          "discharge_condition":condition,"follow_up":follow}
        try:
            r=requests.post(API+"/api/notes/draft",json=payload,timeout=90); r.raise_for_status()
            st.session_state["note_result"]=r.json()
        except Exception as e: st.error(f"接口调用失败：{e}")
    if st.session_state.get("note_result"):
        x=st.session_state["note_result"]
        st.text_area("病历草稿（请医生逐项审核）",x["draft"],height=500)
        st.write("缺失字段：","、".join(x["missing_fields"]) if x["missing_fields"] else "模板必填字段已填写，仍需人工核对")
        st.error(x["warning"])
with policy_tab:
    query=st.text_input("政策问题",placeholder="例如：某药品是否纳入国家医保目录，支付限制是什么？")
    region=st.selectbox("地区",["全国","国家级","北京市","上海市","广东省","浙江省","江苏省","四川省","河南省","湖北省","山东省","其他地区"])
    category=st.selectbox("类别",["综合","药品目录","诊疗项目","医用耗材","支付范围","异地就医","门诊慢特病","DRG/DIP"])
    if st.button("查询官方政策",type="primary"):
        try:
            r=requests.post(API+"/api/policies/search",json={"query":query,"region":region,"category":category,"top_k":8},timeout=60)
            r.raise_for_status(); st.session_state["policy_result"]=r.json()
        except Exception as e: st.error(f"查询失败：{e}")
    if st.session_state.get("policy_result"):
        data=st.session_state["policy_result"]; st.info(data["warning"])
        if not data["results"]: st.warning("无匹配结果。配置实时搜索 API，或先导入官方政策文件。")
        for item in data["results"]:
            with st.expander(item["title"]):
                st.write("地区：",item.get("region"))
                st.write("来源：",item.get("source_type"))
                st.write("发布日期：",item.get("published_date") or "未提供，需核对")
                st.write("生效日期：",item.get("effective_date") or "未提供，需核对")
                st.write("检索时间：",item.get("retrieved_at"))
                st.write(item.get("snippet",""))
                if item.get("url"): st.markdown(f"[打开原始来源]({item['url']})")
        st.caption("检索结果不等于报销结论。核对原文、参保地、险种、医疗机构级别及限定支付条件。")
with about_tab:
    st.markdown("**功能：** 门诊/住院/出院病历草稿、缺项提示、全国省市官方来源目录、官方域名搜索、本地政策导入和检索。\\n\\n**覆盖说明：** 来源目录不是完整政策库；地方政策更新频繁，须按参保地核对原文及有效期。")
