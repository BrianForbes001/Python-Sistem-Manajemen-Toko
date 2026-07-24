import unittest
from unittest.mock import MagicMock

from SistemManajemenToko import (
    Produk, ProdukBuilder, Penjual, Pembeli,
    AdapterPembayaran, OVO, GoPay, SistemManajemenToko,
    CmdAdd, CmdRem, CmdMgr, Facade, ByName
)

class UjiSemuaFitur(unittest.TestCase):

    def setUp(self):
        self.sm = SistemManajemenToko()
        self.sm.produk.clear()
        self.sm.penjual.clear()
        self.sm.pembeli.clear()

        self.penjual = Penjual('Anton', 'pw1', 'Jl. Bahagia')
        self.pembeli = Pembeli('Budi', 'pw2', 'Jl. Taman')
        self.sm.penjual.append(self.penjual)
        self.sm.pembeli.append(self.pembeli)

        builder = ProdukBuilder()
        self.produk = builder.set_nama('Laptop').set_kategori('Elektronik').set_stok(10).set_harga(5000000).build()

    # Unittest
    def test_builder_produk(self):
        self.assertIsInstance(self.produk, Produk)
        self.assertEqual(self.produk.nama, 'Laptop')

    # Unittest
    def test_penjual_tambah_produk(self):
        cmd_mgr = CmdMgr()
        cmd_add = CmdAdd(self.penjual, self.produk)
        cmd_mgr.exec(cmd_add)
        self.assertIn(self.produk, self.penjual.koleksi)

    # Unittest
    def test_undo_redo_tambah_produk(self):
        cmd_mgr = CmdMgr()
        cmd_add = CmdAdd(self.penjual, self.produk)
        cmd_rem = CmdRem(self.penjual, self.produk)
        cmd_mgr.exec(cmd_add)
        self.assertIn(self.produk, self.penjual.koleksi)
        cmd_mgr.exec(cmd_rem)
        self.assertNotIn(self.produk, self.penjual.koleksi)
        cmd_mgr.undo()
        self.assertIn(self.produk, self.penjual.koleksi)
        cmd_mgr.undo()
        self.assertNotIn(self.produk, self.penjual.koleksi)
        cmd_mgr.redo()
        self.assertIn(self.produk, self.penjual.koleksi)
        cmd_mgr.redo()
        self.assertNotIn(self.produk, self.penjual.koleksi)

    # Mocking
    def test_beli_produk_dan_mock_pembayaran(self):
        self.penjual.add(self.produk)
        self.pembeli.beli(self.produk, 2)
        self.assertEqual(self.produk.stok, 8)
        
        mock_gopay = MagicMock(spec=GoPay)
        adapter_gopay = AdapterPembayaran(mock_gopay)
        adapter_gopay.bayar(10000000)
        mock_gopay.bayar.assert_called_once_with(10000000)

        mock_ovo = MagicMock(spec=OVO)
        adapter_ovo = AdapterPembayaran(mock_ovo)
        adapter_ovo.bayar(10000000)
        mock_ovo.bayar.assert_called_once_with(10000000)

    # Unittest
    def test_sorting_produk(self):
        p2 = Produk('Mouse', 'Elektronik', 15, 100000)
        self.penjual.add(self.produk)
        self.penjual.add(p2)
        sorted_produk = ByName().sort(self.sm.produk)
        self.assertEqual(sorted_produk[0].nama, 'Laptop')
        self.assertEqual(sorted_produk[1].nama, 'Mouse')

    # Unittest
    def test_facade_integrasi(self):
        facade = Facade()
        facade.add(self.penjual, self.produk)
        facade.beli(self.pembeli, self.produk, 1)
        self.assertEqual(self.produk.stok, 9)
        self.assertEqual(len(self.pembeli.cart), 1)

if __name__ == '__main__':
    unittest.main()