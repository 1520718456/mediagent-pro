from app.clinical_notes import render_note

def test_missing_fields_are_flagged():
    x=render_note({"note_type":"outpatient","chief_complaint":"头晕"})
    assert "vitals" in x["missing_fields"]
    assert "physical_exam" in x["missing_fields"]
    assert "未提供" in x["draft"]
    assert x["requires_clinician_review"]

def test_discharge_template():
    x=render_note({"note_type":"discharge","hospital_course":"已记录","follow_up":"两周复诊"})
    assert "诊疗经过" in x["draft"]
    assert "随访及注意事项" in x["draft"]
