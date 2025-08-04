import streamlit as st

st.set_page_config(page_title="Grade Calculator", page_icon="🎓", layout="centered")

st.title("🎓 Multi-Student Grade Calculator")
st.markdown("Define your exams once, then enter scores for multiple students.")

# --- SESSION STATE SETUP ---
if "exams" not in st.session_state:
    st.session_state.exams = []
if "final_out_of" not in st.session_state:
    st.session_state.final_out_of = 100
if "students" not in st.session_state:
    st.session_state.students = []

# --- STEP 1: SETUP EXAMS ---
with st.expander("📝 Step 1: Setup Exams", expanded=len(st.session_state.exams) == 0):
    with st.form("exam_setup"):
        num_exams = st.number_input("How many exams?", min_value=1, step=1)
        exams = []
        total_weight = 0

        for i in range(int(num_exams)):
            st.markdown(f"**Exam #{i+1}**")
            col1, col2 = st.columns(2)
            with col1:
                out_of = st.number_input(f"Out of:", min_value=1.0, step=1.0, key=f"out_{i}")
            with col2:
                weight = st.number_input(f"Weight (%)", min_value=0.0, max_value=100.0, step=1.0, key=f"wt_{i}")
            total_weight += weight
            exams.append({'exam_num': i+1, 'out_of': out_of, 'weight': weight})

        final_out_of = st.number_input("📊 What should the final grade be out of?", min_value=1.0, value=100.0)
        submitted = st.form_submit_button("✅ Save Exam Setup")

        if submitted:
            if round(total_weight) != 100:
                st.warning("⚠️ Total exam weights do not add up to 100%!")
            st.session_state.exams = exams
            st.session_state.final_out_of = final_out_of
            st.success("Exam setup saved! Now scroll down to add student scores.")

# --- STEP 2: ENTER STUDENT SCORES ---
if st.session_state.exams:
    st.header("👥 Step 2: Add Student Scores")
    with st.form("student_form", clear_on_submit=True):
        student_name = st.text_input("Student Name")
        scores = {}
        for exam in st.session_state.exams:
            scores[exam['exam_num']] = st.number_input(
                f"Score for Exam #{exam['exam_num']} (out of {exam['out_of']})",
                min_value=0.0,
                max_value=exam['out_of'],
                step=1.0,
                key=f"score_{exam['exam_num']}_{student_name}"
            )
        submitted = st.form_submit_button("➕ Add Student")
        if submitted and student_name:
            st.session_state.students.append({"name": student_name, "scores": scores})
            st.success(f"Added {student_name}'s scores!")

# --- STEP 3: DISPLAY RESULTS ---
if st.session_state.students:
    st.header("📈 Final Grades")
    for student in st.session_state.students:
        with st.expander(f"👤 {student['name']}"):
            total_contribution = 0
            for exam in st.session_state.exams:
                score = student['scores'][exam['exam_num']]
                normalized = (score / exam['out_of']) * exam['weight']
                total_contribution += normalized
                st.write(f"Exam #{exam['exam_num']}: {score} / {exam['out_of']} → {round(normalized, 2)}%")
            final_grade = (total_contribution / 100) * st.session_state.final_out_of
            st.markdown(f"🎯 **Final Grade: `{round(final_grade, 2)} / {st.session_state.final_out_of}`**")

# --- RESET OPTION ---
st.sidebar.title("⚙️ Options")
if st.sidebar.button("🔄 Reset All"):
    st.session_state.exams = []
    st.session_state.final_out_of = 100
    st.session_state.students = []
    st.experimental_rerun()
