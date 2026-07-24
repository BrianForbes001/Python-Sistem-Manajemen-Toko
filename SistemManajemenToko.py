import copy
from abc import ABC, abstractmethod

# --- Exceptions ---
class StokTidakCukup(Exception):
    def __init__(self, nama, stok, jumlah):
        super().__init__(f"Stok produk '{nama}' tidak cukup (sisa: {stok}, minta: {jumlah})")

class ProdukTidakTersedia(Exception):
    def __init__(self, nama):
        super().__init__(f"Produk '{nama}' tidak tersedia.")

# --- Singleton Pattern ---
class SistemManajemenToko:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.produk  = []
            cls._instance.penjual = []
            cls._instance.pembeli = []
        return cls._instance

# --- Decorator Pattern for diskon ---
def diskon(threshold, rate):
    def decorator(func):
        def wrapper(self, *args, **kwargs):
            total = func(self, *args, **kwargs)
            if total > threshold:
                diskon_amt = int(total * rate)
                print(f"Diskon {int(rate*100)}%: -Rp{diskon_amt:,}".replace(',', '.'))
                return total - diskon_amt
            return total
        return wrapper
    return decorator

# --- Produk ---
class Produk:
    def __init__(self, nama, kategori, stok, harga):
        self.nama     = nama
        self.kategori = kategori
        self.stok     = stok
        self.harga    = harga
        self.status   = 'tersedia'
        self._obs     = []
        self.diskon   = False

    def get_harga(self):
        return self.harga

    def __str__(self):
        return f'{self.nama}[{self.kategori}] Rp{self.get_harga():,} (stok:{self.stok})'.replace(',', '.')

    def info(self):
        print(f'Nama    : {self.nama}')
        print(f'Kategori: {self.kategori}')
        print(f'Stok    : {self.stok}')
        print(f'Harga   : Rp{self.get_harga():,}')
        print(f'Status  : {self.status}\n')

    def tambah_stok(self, n):
        self.stok  += n
        self.status = 'tersedia'

    def kurangi_stok(self, n):
        if n > self.stok:
            raise StokTidakCukup(self.nama, self.stok, n)
        self.stok -= n
        if self.stok == 0:
            self.status = 'kosong'
            self._notify(f"Stok '{self.nama}' habis")

    def attach(self, obs):
        self._obs.append(obs)

    def _notify(self, msg):
        for o in self._obs:
            o.update(msg)

    def clone(self):
        return copy.deepcopy(self)

# --- Builder Pattern ---
class ProdukBuilder:
    def __init__(self):
        self.nama     = False
        self.kategori = False
        self.stok     = False
        self.harga    = False
        self.status   = False

    def set_nama(self, nama):
        self.nama = nama
        return self

    def set_kategori(self, kategori):
        self.kategori = kategori
        return self

    def set_stok(self, stok):
        self.stok = stok
        return self

    def set_harga(self, harga):
        self.harga = harga
        return self

    def set_status(self, status):
        self.status = status
        return self

    def build(self):
        return Produk(self.nama, self.kategori, self.stok, self.harga)

# --- Pengguna & Factory Method ---
class Pengguna(ABC):
    def __init__(self, nama, password, alamat):
        self.nama      = nama
        self._password = password
        self.alamat    = alamat

    def check_password(self, pw):
        return pw == self._password

    @abstractmethod
    def info(self):
        pass

class Penjual(Pengguna):
    def __init__(self, nama, password, alamat):
        super().__init__(nama, password, alamat)
        self.koleksi = []

    def add(self, produk):
        self.koleksi.append(produk)
        SistemManajemenToko().produk.append(produk)
        produk.attach(self)

    def remove(self, produk):
        if produk in self.koleksi:
            self.koleksi.remove(produk)
            SistemManajemenToko().produk.remove(produk)

    def update(self, msg):
        print(f'[Notif {self.nama}]: {msg}')

    def info(self):
        print('=== Informasi Penjual ===')
        print(f'Nama Penjual   : {self.nama}') 
        print(f'Alamat Penjual : {self.alamat}')
        if not self.koleksi:
            print("  (Belum ada produk yang ditambahkan)\n")
        else:
            print(f'Daftar Produk : ')
            for p in self.koleksi:
                print(' -', p)

class Pembeli(Pengguna):
    def __init__(self, nama, password, alamat):
        super().__init__(nama, password, alamat)
        self.cart = []

    def beli(self, produk, n):
        toko = SistemManajemenToko()
        if produk not in toko.produk or produk.status != 'tersedia':
            raise ProdukTidakTersedia(produk.nama)
        produk.kurangi_stok(n)
        c = produk.clone()
        c.stok = n
        self.cart.append(c)

    @diskon(100_000, 0.05)
    def total_transaksi(self):
        return sum(item.stok * item.harga for item in self.cart)
    
    def lihat(self):
        if not self.cart:
            print("\n(Keranjang masih kosong)")
            return
        print('\nKeranjang:')
        for c in self.cart:
            print(f"{c.nama} x{c.stok} = Rp{c.stok * c.harga:,}".replace(',', '.'))
        total = self.total_transaksi() 
        print(f"Total bayar = Rp{total:,}\n".replace(',', '.'))

    def info(self):
        print('\n=== Informasi Pembeli ===')
        print(f'Nama Pembeli   : {self.nama}')
        print(f'Alamat Pembeli : {self.alamat}')

def pengguna_factory(jenis, nama, pw, alamat):
    sm = SistemManajemenToko()
    if jenis == 'penjual':
        u = Penjual(nama, pw, alamat)
        sm.penjual.append(u)
    else:
        u = Pembeli(nama, pw, alamat)
        sm.pembeli.append(u)
    return u

# --- Iterator & Generator ---
class ProdukIterator:
    def __init__(self, ls):
        self._ = [p for p in ls if p.status == 'tersedia']
        self.i = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.i >= len(self._):
            raise StopIteration
        p = self._[self.i]
        self.i += 1
        return p

def produk_tersedia(ls):
    for p in ls:
        if p.status == 'tersedia':
            yield p

# --- Adapter Pattern ---
class Pembayaran(ABC):
    @abstractmethod
    def bayar(self, jumlah):
        pass

class OVO(Pembayaran):
    def bayar(self, jumlah):
        print(f'Bayar Rp{jumlah:,} via OVO')

class GoPay(Pembayaran):
    def bayar(self, jumlah):
        print(f'Bayar Rp{jumlah:,} via GoPay')

class AdapterPembayaran:
    def __init__(self, pr):
        self.pr = pr

    def bayar(self, jumlah):
        self.pr.bayar(jumlah)

# --- Strategy Pattern ---
class Strategy(ABC):
    @abstractmethod
    def sort(self, ls):
        pass

class ByName(Strategy):
    def sort(self, ls):
        return sorted(ls, key=lambda p: p.nama)

class ByPrice(Strategy):
    def sort(self, ls):
        return sorted(ls, key=lambda p: p.harga)

class ContextStr:
    def __init__(self, s):
        self.s = s

    def exec(self, ls):
        for p in self.s.sort(ls):
            print(p)

# --- Command Pattern ---
class Command(ABC):
    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def undo(self):
        pass

class CmdAdd(Command):
    def __init__(self, pen, p):
        self.pen = pen
        self.p = p

    def execute(self):
        self.pen.add(self.p)

    def undo(self):
        self.pen.remove(self.p)

class CmdRem(Command):
    def __init__(self, pen, p):
        self.pen = pen
        self.p = p

    def execute(self):
        self.pen.remove(self.p)

    def undo(self):
        self.pen.add(self.p)

class CmdMgr:
    def __init__(self):
        self.u = []
        self.r = []

    def exec(self, c):
        c.execute()
        self.u.append(c)
        self.r.clear()

    def undo(self):
        if self.u:
            c = self.u.pop()
            c.undo()
            self.r.append(c)

    def redo(self):
        if self.r:
            c = self.r.pop()
            c.execute()
            self.u.append(c)

# --- Facade Pattern ---
class Facade:
    def __init__(self):
        self.sm = SistemManajemenToko()
        self.cm = CmdMgr()

    def add(self, pen, p):
        self.cm.exec(CmdAdd(pen, p))

    def rem(self, pen, p):
        self.cm.exec(CmdRem(pen, p))

    def undo(self):
        self.cm.undo()

    def redo(self):
        self.cm.redo()

    def beli(self, pemb, p, n):
        pemb.beli(p, n)

    def lihat(self, pemb):
        pemb.lihat()

    def sortir(self, strat):
        ContextStr(strat).exec(self.sm.produk)

# === Pra-daftar Akun ===
sm = SistemManajemenToko()
sm.penjual.append(Penjual('Andi','pw1','Jl. Mawar'))
sm.penjual.append(Penjual('Budi',  'pw2','Jl. Melati'))
sm.pembeli.append(Pembeli('Caca','pw3','Jl. Anggrek'))
sm.pembeli.append(Pembeli('Diana',  'pw4','Jl. Tulip'))

# === CLI dengan Login/Daftar & Try/Except ===
def main():
    facade = Facade()
    sm     = SistemManajemenToko()
    while True:
        print('\nLogin sebagai:')
        print('1. Penjual')
        print('2. Pembeli')
        print('3. Keluar')
        try:
            choice = int(input('Pilih (angka): '))
        except ValueError:
            print('Pilihan harus angka.')
            continue
        if choice == 3:
            break

        role = 'penjual' if choice == 1 else 'pembeli'

        user = None
        while True:
            print(f'\n=== {role.title()} ===')
            print('1. Login Akun')
            print('2. Daftar Akun')
            print('3. Kembali')
            try:
                sub = int(input('Pilih (angka): '))
            except ValueError:
                print('Harap masukkan angka.')
                continue
            if sub == 3:
                break
            if sub not in (1,2):
                print('Pilihan tidak valid.')
                continue

            nama = input('Username: ').strip()
            pw   = input('Password: ').strip()
            if sub == 2:
                alamat = input('Alamat: ').strip()
                # ambil list store sesuai role
                store = sm.penjual if role=='penjual' else sm.pembeli
                # cek duplicate username
                if any(u.nama == nama for u in store):
                    print(f'Username "{nama}" sudah terdaftar. Silakan pilih username lain.')
                    continue
                user = pengguna_factory(role, nama, pw, alamat)
                print(f'Akun baru {role} "{nama}" berhasil dibuat.')
                break
            else:
                store = sm.penjual if role=='penjual' else sm.pembeli
                user = next((u for u in store if u.nama==nama), None)
                if not user:
                    print('User tidak ditemukan.')
                    continue
                if not user.check_password(pw):
                    print('Password salah.')
                    continue
                break

        if not user:
            continue

        print(f'\n✅ Berhasil masuk: {user.nama}')

        # Menu Utama
        if role == 'penjual':
            while True:
                print('\n=== Menu Penjual ===')
                print('1. Tambah Produk')
                print('2. Hapus Produk')
                print('3. Tambah Stok Produk')
                print('4. Info')
                print('5. Undo')
                print('6. Redo')
                print('7. Logout')
                try:
                    cmd = int(input('Pilih (angka): '))
                except ValueError:
                    print('Harap masukkan angka.')
                    continue
                if cmd == 7:
                    break
                if cmd == 1:
                    nama_p   = input('Nama produk: ').strip()
                    kategori = input('Kategori: ').strip()
                    try:
                        stok  = int(input('Stok: '))
                        harga = int(input('Harga: '))
                    except ValueError:
                        print('Stok & Harga harus angka.')
                        continue
                    p = Produk(nama_p, kategori, stok, harga)
                    facade.add(user, p)
                elif cmd == 2:
                    nama_h = input('Nama produk hapus: ').strip()
                    p = next((pp for pp in user.koleksi if pp.nama==nama_h), None)
                    if p:
                        facade.rem(user, p)
                    else:
                        print('Produk tidak ditemukan.')
                elif cmd == 3:
                    nama_stok = input('Nama produk: ').strip()
                    p = next((pp for pp in user.koleksi if pp.nama == nama_stok), None)
                    if not p:
                        print('Produk tidak ditemukan.')
                        continue
                    try:
                        tambah = int(input('Jumlah stok yang ingin ditambah: '))
                    except ValueError:
                        print('Input harus angka.')
                        continue
                    p.tambah_stok(tambah)
                    print(f'Stok {p.nama} berhasil ditambah {tambah}. Stok sekarang: {p.stok}')
                elif cmd == 4:
                    user.info()
                elif cmd == 5:
                    facade.undo()
                elif cmd == 6:
                    facade.redo()
                else:
                    print('Pilihan tidak valid.')
        else:
            while True:
                print('\n=== Menu Pembeli ===')
                print('1. Lihat Katalog')
                print('2. Sorting Katalog')
                print('3. Beli Produk')
                print('4. Lihat Keranjang')
                print('5. Bayar')
                print('6. Logout')
                try:
                    cmd = int(input('Pilih (angka): '))
                except ValueError:
                    print('Harap masukkan angka.')
                    continue
                if cmd == 6:
                    break

                if cmd == 1:
                    if not sm.produk:
                        print('\n(Katalog masih kosong)')
                    else:
                        print('\nKatalog :')
                        for i,p in enumerate(sm.produk,1):
                            print(f'{i}. {p}')

                elif cmd == 2:
                    if not sm.produk:
                        print('\n(Katalog masih kosong)')
                    else:
                        print('\nSorting katalog berdasarkan:')
                        print('1. Nama (A-Z)')
                        print('2. Harga (termurah-termahal)')
                        try:
                            pil_sort = int(input('Pilih (angka): '))
                        except ValueError:
                            print('Input harus angka')
                            continue
                        if pil_sort == 1:
                            strat = ByName()
                            print('\nKatalog Sorting Nama:')
                        elif pil_sort == 2:
                            strat = ByPrice()
                            print('\nKatalog Sorting Harga:')
                        else:
                            print('Pilihan tidak valid.')
                            continue
                        facade.sortir(strat)

                elif cmd == 3:
                    try:
                        idx = int(input('No. produk: ')) - 1
                        qty = int(input('Jumlah: '))
                    except ValueError:
                        print('Harap masukkan angka yang valid.')
                        continue
                    if 0 <= idx < len(sm.produk):
                        try:
                            facade.beli(user, sm.produk[idx], qty)
                            print(f"Berhasil menambahkan {qty} x {sm.produk[idx].nama} ke keranjang.")
                        except StokTidakCukup as e:
                            print(e)  
                        except ProdukTidakTersedia as e:
                            print(e)  
                    else:
                        print('Produk tidak ditemukan')
                        continue

                elif cmd == 4:
                    user.lihat()

                elif cmd == 5:
                    if not user.cart:
                        print("\n(Keranjang masih kosong)\n")
                        continue

                    total = user.total_transaksi()
                    print(f"\nTotal yang harus dibayar: Rp{total:,}".replace(',', '.'))

                    print('Metode pembayaran:')
                    print('1. OVO')
                    print('2. GoPay')
                    try:
                        m = int(input('Pilih (angka): '))
                    except ValueError:
                        print('Harap masukkan angka')
                        continue
                    if m == 1:
                        metode = OVO()
                    elif m == 2:
                        metode = GoPay()
                    else:
                        print("Metode tidak valid.")
                        continue

                    adapter = AdapterPembayaran(metode)
                    adapter.bayar(total)
                    user.cart.clear()
                
                else:
                    print('Pilihan tidak valid.')

    print('\nTerima kasih telah berkunjung. 😁 ')

if __name__ == '__main__':
    main()