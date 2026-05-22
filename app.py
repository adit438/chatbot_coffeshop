import streamlit as st
from FSM import CoffeeFSM

# Konfigurasi Halaman
st.set_page_config(page_title="Logic Coffee Shop", page_icon="☕", layout="wide")

# Styling CSS 
st.markdown("""
<style>
.stMetric { background-color: #f0f2f6; padding: 15px; border-radius: 10px; border: 1px solid #e0e0e0; }
.stChatMessage { padding: 10px; }
</style>
""", unsafe_allow_html=True)

# Inisialisasi Session State (Mesin FSM dan Histori Chat)
if 'bot' not in st.session_state:
    st.session_state.bot = CoffeeFSM()
    st.session_state.history = [{"role": "assistant", "content": st.session_state.bot.get_response()}]

# Header
st.title("☕ Logic Coffee Shop")
st.markdown("---")

# Layout Utama dengan Tab
tab1, tab2 = st.tabs(["💬 Chat Pemesanan", "📋 Daftar Menu"])

# --- TAB 1: CHATBOT UI ---
with tab1:
    col_chat, col_info = st.columns([2, 1])
    
    # Bagian Kanan: Informasi Keranjang
    with col_info:
        st.subheader("🛒 Keranjang")
        if st.session_state.bot.cart:
            total = 0
            for i, item in enumerate(st.session_state.bot.cart):
                subtotal = item['price'] * item['qty']
                total += subtotal
                st.markdown(f"**{i+1}. {item['emoji']} {item['item'].capitalize()}**")
                st.caption(f"{item['qty']} x Rp {item['price']:,} = Rp {subtotal:,}")
            st.divider()
            st.metric("Total Tagihan", f"Rp {total:,}")
            
            if st.button("Kosongkan Keranjang", use_container_width=True):
                st.session_state.bot.cart = []
                st.session_state.bot.state = st.session_state.bot.state.IDLE # Kembalikan state
                st.rerun()
        else:
            st.info("Keranjang masih kosong.")
            
        st.markdown("---")
        st.caption(f"Status Bot: `{st.session_state.bot.state.name}`")
        if st.button("Reset Sistem", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    # Bagian Kiri: Chat Interface
    with col_chat:
        chat_container = st.container(height=500)
        
        # Render Chat History
        with chat_container:
            for msg in st.session_state.history:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])
                    
        # Input User
        if prompt := st.chat_input("Contoh: Pesan 2 kopi dan 1 teh..."):
            # 1. Tampilkan input user
            st.session_state.history.append({"role": "user", "content": prompt})
            
            # 2. Proses di FSM
            st.session_state.bot.step(prompt)
            bot_reply = st.session_state.bot.get_response()
            
            # 3. Simpan respon bot
            st.session_state.history.append({"role": "assistant", "content": bot_reply})
            
            # 4. Rerun UI
            st.rerun()

# --- TAB 2: MENU UI ---
with tab2:
    st.header("Daftar Menu Kami")
    st.markdown("Minuman terbaik diracik dengan *logika* dan *cinta*.")
    
    # Ambil data dari NLP engine
    menu_items = st.session_state.bot.nlp.menu_data
    cols = st.columns(2)
    
    # Menampilkan Menu ke dalam Grid Layout
    for index, (key, data) in enumerate(menu_items.items()):
        with cols[index % 2]:
            st.container()
            st.markdown(f"### {data['emoji']} {key.capitalize()}")
            st.markdown(f"*{data['desc']}*")
            st.metric(label="Harga", value=f"Rp {data['price']:,}")
            st.markdown("---")