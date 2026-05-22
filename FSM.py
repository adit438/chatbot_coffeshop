from enum import Enum, auto
from engine import NLPEngine

# Membuat class State untuk FSM
class State(Enum):
    IDLE = auto()
    ORDERING = auto()
    CONFIRMATION = auto()
    PAYMENT = auto()

class CoffeeFSM:
    def __init__(self):
        # Inisialisasi awal State dan keranjang (cart)
        self.state = State.IDLE
        self.nlp = NLPEngine()
        self.cart = []
        self.response = "Halo! Mau pesan apa hari ini? Ketik 'menu' untuk melihat pilihan."
        
    def get_response(self):
        return self.response
        
    def calculate_total(self):
        return sum(item['price'] * item['qty'] for item in self.cart)

    def get_menu_text(self):
        """Rangkuman teks daftar menu untuk chatbot"""
        teks_menu = "**Daftar Menu Logic Coffee:**\n\n"
        for key, data in self.nlp.menu_data.items():
            teks_menu += f"- {data['emoji']} **{key.capitalize()}** (Rp {data['price']:,}): *{data['desc']}*\n"
        teks_menu += "\nSilakan ketik pesanan Anda (contoh: *'Pesan 2 teh dan 1 espresso'*)."
        return teks_menu
        
    def step(self, user_input):
        """Fungsi utama penggerak FSM / Transisi Antar State"""
        intent = self.nlp.detect_intent(user_input)
        
        # Global Reset
        if intent == "RESET":
            self.state = State.IDLE
            self.cart = []
            self.response = "Sistem di-reset. Halo! Mau pesan apa hari ini?"
            return
            
        if self.state == State.IDLE:
            if intent == "ASK_MENU":
                self.response = self.get_menu_text()
            else:
                orders = self.nlp.parse_orders(user_input)
                if orders:
                    self.cart.extend(orders)
                    self.state = State.ORDERING
                    self.response = "Pesanan ditambahkan. Ada lagi? (Ketik 'bayar' untuk selesai)"
                else:
                    self.response = "Maaf saya kurang mengerti. Ketik 'menu' untuk melihat pilihan."
                    
        elif self.state == State.ORDERING:
            if intent == "CHECKOUT":
                if len(self.cart) > 0:
                    self.state = State.CONFIRMATION
                    total = self.calculate_total()
                    self.response = f"Total tagihan Anda Rp {total:,}. Lanjut ke pembayaran? (Ya/Tidak)"
                else:
                    self.response = "Keranjang Anda kosong. Pesan sesuatu dulu yuk!"
            elif intent == "ASK_MENU":
                self.response = self.get_menu_text()
            else:
                orders = self.nlp.parse_orders(user_input)
                if orders:
                    self.cart.extend(orders)
                    self.response = "Pesanan tambahan dimasukkan ke keranjang. Ada lagi?"
                else:
                    self.response = "Pesanan tidak dikenali. Ketik 'bayar' jika sudah selesai."

        elif self.state == State.CONFIRMATION:
            if intent == "YES":
                self.state = State.PAYMENT
                self.response = "Terima kasih! Pesanan sedang disiapkan. Silakan lakukan pembayaran di kasir."
            elif intent == "NO":
                self.state = State.ORDERING
                self.response = "Baik, kembali ke pemesanan. Ingin tambah atau ubah pesanan?"
            else:
                self.response = "Mohon jawab dengan 'Ya' atau 'Tidak'."
                
        elif self.state == State.PAYMENT:
            self.response = "Transaksi sudah selesai. Ketik 'reset' untuk memulai pesanan baru."