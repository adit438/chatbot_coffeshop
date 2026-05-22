import re

class NLPEngine:
    def __init__(self):
        # Inisialisasi Data Menu
        self.menu_data = {
            "kopi": {"price": 15000, "emoji": "☕", "desc": "Kopi hitam klasik"},
            "latte": {"price": 20000, "emoji": "🥛", "desc": "Espresso dengan susu steamed"},
            "teh": {"price": 10000, "emoji": "🍵", "desc": "Teh melati hangat"},
            "espresso": {"price": 18000, "emoji": "⚡", "desc": "Shot kopi murni pekat"}
        }
        
        # Regex (Regular Expression) Setup
        self.re_split = r'[,|dan|serta]+'
        self.re_reduce = r'(kurang|hapus|batal|cancel|remove)\s*(\d+)?\s*([a-zA-Z]+)'
        
    def _parse_single_segment(self, text):
        """Memproses item dan jumlah di dalam satu segmen kalimat"""
        # Mencari pola angka dan teks (contoh: "2 kopi" atau "kopi 2")
        match = re.search(r'(\d+)\s*([a-zA-Z]+)|([a-zA-Z]+)\s*(\d+)', text)
        if match:
            if match.group(1): 
                qty = int(match.group(1))
                item = match.group(2).lower()
            else:
                item = match.group(3).lower()
                qty = int(match.group(4))
                
            if item in self.menu_data:
                return {
                    "item": item,
                    "qty": qty,
                    "price": self.menu_data[item]['price'],
                    "emoji": self.menu_data[item]['emoji']
                }
        return None

    def parse_orders(self, full_text):
        """Memecah kalimat majemuk menjadi list pesanan"""
        segments = re.split(self.re_split, full_text.lower())
        found_orders = []
        for segment in segments:
            if segment.strip():
                order = self._parse_single_segment(segment)
                if order:
                    found_orders.append(order)
        return found_orders

    def detect_intent(self, text):
        """Mendeteksi maksud pengguna untuk kontrol FSM"""
        text = text.lower()
        if re.search(r"(reset|ulang|batal semua)", text):
            return "RESET"
        if re.search(r"(menu|daftar|apa saja|jual apa|list)", text):
            return "ASK_MENU"
        if re.search(r"(bayar|selesai|checkout|cukup)", text):
            return "CHECKOUT"
        if re.search(r"(ya|yes|oke|betul|siap|lanjut)", text):
            return "YES"
        if re.search(r"(tidak|nggak|batal|nanti)", text):
            return "NO"
        if re.search(self.re_reduce, text):
            return "REDUCE_ITEM"
        
        return "UNKNOWN"