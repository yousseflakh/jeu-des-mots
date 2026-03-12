import streamlit as st
import random
import time

# --- إعدادات الصفحة ---
st.set_page_config(page_title="Global Word Master Streamlit", page_icon="🎮")

# --- CSS لتجميل الواجهة ---
st.markdown("""
    <style>
    .main { background-color: #0a0a1e; color: white; }
    .stButton>button { width: 100%; border-radius: 10px; height: 3em; font-size: 18px; }
    .q-box { background-color: #1e1e32; padding: 20px; border-radius: 15px; border: 2px solid #00ffff; text-align: center; margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

# --- إدارة البيانات (Session State) ---
if 'words_db' not in st.session_state:
    st.session_state.words_db = [
        {"q": "House", "a": "Maison"},
        {"q": "Book", "a": "Livre"},
        {"q": "Sun", "a": "Soleil"}
    ]

if 'score' not in st.session_state: st.session_state.score = 0
if 'lives' not in st.session_state: st.session_state.lives = 3
if 'game_over' not in st.session_state: st.session_state.game_over = False
if 'view' not in st.session_state: st.session_state.view = "GAME"
if 'current_target' not in st.session_state: st.session_state.current_target = None
if 'current_options' not in st.session_state: st.session_state.current_options = []
if 'feedback' not in st.session_state: st.session_state.feedback = None

# --- وظائف مساعدة ---
def reset_round():
    if not st.session_state.words_db:
        return
    target = random.choice(st.session_state.words_db)
    pool = ["Water", "Apple", "Friend", "Street", "Cloud", "Bird", "Chat", "Chien"]
    wrong = random.sample([w for w in pool if w.lower() != target['a'].lower()], 2)
    options = [target['a']] + wrong
    random.shuffle(options)
    st.session_state.current_target = target
    st.session_state.current_options = options
    st.session_state.feedback = None

def handle_answer(choice):
    if choice == st.session_state.current_target['a']:
        st.session_state.score += 10
        st.session_state.feedback = ("✅ Correct!", "success")
    else:
        st.session_state.lives -= 1
        st.session_state.feedback = (f"❌ Faux! C'était: {st.session_state.current_target['a']}", "error")
        if st.session_state.lives <= 0:
            st.session_state.game_over = True
    
    # انتظار قصير للتشويق قبل الانتقال
    time.sleep(1)
    if not st.session_state.game_over:
        reset_round()
    st.rerun()

# --- القائمة الجانبية (إدارة القاموس) ---
with st.sidebar:
    st.title("⚙️ Settings")
    if st.button("🎮 Play Game"): st.session_state.view = "GAME"
    if st.button("📖 Dictionary"): st.session_state.view = "LIST"
    
    st.write("---")
    st.subheader("Add New Word")
    new_q = st.text_input("Word (Target)")
    new_a = st.text_input("Translation")
    if st.button("➕ Save Word"):
        if new_q and new_a:
            st.session_state.words_db.append({"q": new_q, "a": new_a})
            st.success("Saved!")
            st.rerun()

# --- عرض واجهة اللعبة ---
if st.session_state.view == "GAME":
    st.title("🚀 Global Word Master Pro")
    
    col1, col2 = st.columns(2)
    col1.metric("Score", st.session_state.score)
    col2.metric("Lives", "❤️" * st.session_state.lives)

    if st.session_state.game_over:
        st.error("💥 GAME OVER")
        if st.button("🔄 Restart"):
            st.session_state.score = 0
            st.session_state.lives = 3
            st.session_state.game_over = False
            reset_round()
            st.rerun()
    else:
        if st.session_state.current_target is None:
            reset_round()

        # عرض السؤال
        st.markdown(f"""<div class='q-box'><h2>{st.session_state.current_target['q']}</h2></div>""", unsafe_allow_html=True)

        # عرض الرسائل التوضيحية (صح/خطأ)
        if st.session_state.feedback:
            msg, type = st.session_state.feedback
            if type == "success": st.success(msg)
            else: st.error(msg)

        # أزرار الخيارات
        cols = st.columns(3)
        for i, opt in enumerate(st.session_state.current_options):
            if cols[i].button(opt, key=f"opt_{i}"):
                handle_answer(opt)

# --- عرض واجهة القاموس ---
elif st.session_state.view == "LIST":
    st.title("📖 Dictionary Management")
    
    for i, w in enumerate(st.session_state.words_db):
        col_text, col_edit, col_del = st.columns([3, 1, 1])
        col_text.write(f"**{w['q']}** = {w['a']}")
        
        if col_del.button("🗑️", key=f"del_{i}"):
            st.session_state.words_db.pop(i)
            st.rerun()
        
        # تعديل الكلمة
        if col_edit.button("📝", key=f"edit_{i}"):
            st.session_state.edit_idx = i

    if 'edit_idx' in st.session_state:
        idx = st.session_state.edit_idx
        st.write("---")
        st.subheader(f"Editing: {st.session_state.words_db[idx]['q']}")
        edit_q = st.text_input("New Word", value=st.session_state.words_db[idx]['q'])
        edit_a = st.text_input("New Translation", value=st.session_state.words_db[idx]['a'])
        if st.button("Update"):
            st.session_state.words_db[idx] = {"q": edit_q, "a": edit_a}
            del st.session_state.edit_idx
            st.rerun()