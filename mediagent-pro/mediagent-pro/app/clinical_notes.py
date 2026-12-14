from app.llm import maybe_rewrite_note

TITLES = {"outpatient":"门诊病历","inpatient":"住院入院记录","discharge":"出院小结"}
def val(x):
    return x.strip() if isinstance(x,str) and x.strip() else "未提供，需医生补充/核实"

def missing_fields(p):
    required = {
      "outpatient":["chief_complaint","present_illness","vitals","physical_exam","assessment","plan"],
      "inpatient":["chief_complaint","present_illness","past_history","vitals","physical_exam","assessment","plan"],
      "discharge":["assessment","hospital_course","discharge_condition","medication_history","follow_up"]
    }[p["note_type"]]
    return [x for x in required if not str(p.get(x,"")).strip()]

def render_note(p):
    kind=p["note_type"]; sections=[f"# {TITLES[kind]}"]
    patient=p.get("patient_context",{})
    sections.append("## 患者基本信息\\n"+"；".join(f"{k}：{val(v)}" for k,v in patient.items()) if patient
                    else "## 患者基本信息\\n未提供，需医生补充/核实")
    def add(label,key): sections.append(f"## {label}\\n{val(p.get(key,''))}")
    if kind in ("outpatient","inpatient"):
        for label,key in [("主诉","chief_complaint"),("现病史","present_illness"),("既往史","past_history"),
          ("用药史","medication_history"),("过敏史","allergy_history")]: add(label,key)
        if kind=="inpatient":
            add("家族史","family_history"); add("个人史/社会史","social_history")
        for label,key in [("生命体征","vitals"),("体格检查","physical_exam"),("辅助检查","tests"),
          ("初步诊断（医生填写/确认）","assessment"),("诊疗计划（医生填写/确认）","plan")]: add(label,key)
    else:
        for label,key in [("入院诊断/出院诊断（医生确认）","assessment"),("诊疗经过","hospital_course"),
          ("出院情况","discharge_condition"),("出院带药（按已核实医嘱填写）","medication_history"),
          ("随访及注意事项（医生确认）","follow_up"),("过敏史","allergy_history")]: add(label,key)
    draft="\\n\\n".join(sections)
    return {"note_type":kind,"title":TITLES[kind],"draft":maybe_rewrite_note(draft,p),
      "missing_fields":missing_fields(p),"requires_clinician_review":True,
      "warning":"AI生成草稿，不是正式病历。请逐项核对原始资料、补齐缺项并由有资质医生审核签署。不得补造病史、体征、检查、诊断或医嘱。"}
