# Desktop Widget Manager (PyQt6)

Aplikasi Desktop Widget Manager minimalis, modern, dan responsif yang dibangun menggunakan Python dan PyQt6. Aplikasi ini menyediakan berbagai widget desktop interaktif yang dapat diubah ukurannya (*resizable*), dipindahkan (*draggable*), dan disesuaikan penempatannya secara fleksibel.

## 🌟 Fitur Utama & Widget yang Tersedia

1. **Music Wave Visualizer (`music.py`)**:
   - Visualisasi gelombang audio sistem *real-time* yang responsif.
   - **Pembaruan Stabilitas**: Dilengkapi dengan manajemen siklus hidup COM yang aman (`CoInitialize`/`CoUninitialize`) dan fitur *auto-recovery* (jika volume hening selama 3 detik, visualizer otomatis mendeteksi dan menghubungkan kembali ke perangkat audio default yang aktif).

2. **Todo Task List (`todo.py`)**:
   - Daftar tugas interaktif dengan fitur tambah, edit, dan hapus.
   - **Pembaruan UI**: Mendukung *Double-Click* untuk mengedit teks tugas secara instan, hover efek modern untuk tombol aksi, serta pembungkusan teks (*word-wrapping*) otomatis saat widget diubah ukurannya.

3. **Clock Widget (`clock.py`)**:
   - Jam digital estetik dengan tanggal dan waktu real-time.

4. **System Monitor (`system.py`)**:
   - Pemantauan penggunaan sumber daya sistem (seperti CPU dan RAM) secara real-time.

5. **Weather Widget (`weather.py`)**:
   - Menampilkan informasi cuaca terkini yang diperbarui secara berkala.

6. **App Launcher & Quick Access (`launcher.py`, `quick_access.py`)**:
   - Jalan pintas cepat untuk membuka aplikasi dan berkas favorit langsung dari desktop Anda.

---

## 🛠️ Persyaratan Sistem

Untuk menjalankan proyek dari kode sumber, Anda memerlukan:
- **Python 3.10** (Sangat disarankan)
- **Library Dependensi**:
  - `PyQt6` (Untuk Framework UI)
  - `pycaw` (Untuk pengambilan data audio puncak sistem)
  - `comtypes` (Untuk komunikasi interop COM Windows)

---

## 🚀 Cara Menjalankan Aplikasi

Ada dua cara untuk menjalankan aplikasi ini:

### 1. Menggunakan File Executable (Rekomendasi & Praktis)
Cukup jalankan file **`widget.exe`** di folder utama. File binary ini mandiri dan sudah membundel seluruh library yang dibutuhkan di dalamnya.

### 2. Menjalankan dari Kode Sumber (Python)
- Klik dua kali file **`run_widget.bat`** di Windows Explorer.
- Atau aktifkan terminal dan jalankan menggunakan interpreter Python yang tepat:
  ```powershell
  & C:\Users\davih\AppData\Local\Programs\Python\Python310\python.exe widget.py
  ```

---

## 📦 Cara Membangun Executable Baru (Build)

Jika Anda melakukan perubahan pada kode sumber Python dan ingin memperbarui file executable `widget.exe`:

1. Pastikan Anda berada di direktori proyek.
2. Jalankan perintah kompilasi menggunakan PyInstaller dari environment Python 3.10:
   ```powershell
   & C:\Users\davih\AppData\Local\Programs\Python\Python310\Scripts\pyinstaller.exe --noconfirm --clean widget.spec
   ```
3. Setelah proses kompilasi selesai, salin file `dist/widget.exe` ke direktori root untuk menggantikan executable lama.

---

## 📂 Struktur Proyek

```text
├── widgets/            # Kode sumber masing-masing widget
│   ├── base.py         # Kelas dasar widget frameless & resizable
│   ├── clock.py        # Widget jam
│   ├── launcher.py     # Widget peluncur aplikasi
│   ├── music.py        # Widget visualizer musik
│   ├── quick_access.py # Widget akses cepat
│   ├── system.py       # Widget monitor CPU/RAM
│   ├── todo.py         # Widget daftar tugas (Todo)
│   └── weather.py      # Widget cuaca
├── widget.py           # Aplikasi utama (Widget Manager)
├── widget.spec         # Konfigurasi PyInstaller untuk kompilasi .exe
├── run_widget.bat      # Script batch launcher
├── widget_config.json  # File konfigurasi tata letak & posisi widget
└── .gitignore          # File pengecualian git
```
