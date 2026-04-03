# ⚔️ Total Command: Tactical War Simulator

**Total Command** adalah game strategi real-time (RTS) berbasis Python yang dikembangkan menggunakan library **Pygame**. Game ini menantang pemain untuk mengelola ekonomi melalui penambangan emas dan membangun pasukan untuk menghancurkan benteng musuh sambil mempertahankan markas sendiri.

---

## 🚀 Fitur Utama

### 1. 🎮 Gameplay & Strategy
- **Economic Management**: Spawn *Miner* untuk mengumpulkan emas dari tambang. Tanpa ekonomi yang kuat, kamu tidak bisa membangun pasukan.
- **Unit Stance System**: Kendalikan pasukan dengan mode **ATTACK** (maju menyerang) atau **DEFEND** (mundur dan menjaga garis pertahanan di depan tambang).
- **Dynamic Difficulty**: Pilih tantanganmu dari level **Easy**, **Medium**, hingga **Hard** dengan kecerdasan AI yang adaptif.
- **Unit Index**: Ensiklopedia interaktif untuk mengecek statistik detail (HP, ATK, Speed, Cost) setiap unit dengan animasi real-time.

### 2. 💥 "Juicy" Game Feel (Visual Effects)
- **Particle System**: Efek ledakan kepingan tubuh saat unit gugur di medan perang.
- **Camera Shake**: Efek layar bergetar (gempa) saat markas menerima serangan berat.
- **Floating Damage Text**: Indikator angka kerusakan RPG-style yang muncul saat terjadi pertempuran.
- **Hit-Flash Effect**: Unit akan berkedip putih sepersekian detik saat menerima damage untuk memberikan feedback visual yang jelas.
- **Parallax Background**: Lingkungan dengan awan dan gunung yang bergerak dengan kecepatan berbeda memberikan efek kedalaman (3D depth).

### 3. 🔊 Audio Immersive
- Soundtrack latar belakang yang epik.
- Sound Effect (SFX) khusus untuk kondisi **Victory** dan **Defeat**.

---

## 💂 Unit Classes
Terdapat 7 jenis unit dengan spesialisasi unik:
* **Miner**: Tulang punggung ekonomi.
* **Kesatria**: Tanker jarak dekat dengan HP tinggi.
* **Archer**: Penembak jarak jauh.
* **Wizard**: Damage area mematikan.
* **Goblin**: Unit penyerbu yang sangat cepat.
* **Golem**: Raksasa batu dengan daya tahan luar biasa.
* **Dragon**: Penguasa udara dengan semburan api.

---

## 💻 Spesifikasi Teknis
- **Language**: Python 3.12+
- **Library**: `pygame`
- **Architecture**: Object-Oriented Programming (OOP) dengan pemisahan logika simulasi, manajemen unit, dan rendering.

---

## ⚙️ Instalasi & Cara Menjalankan

1. Pastikan Python sudah terinstal di sistem kamu.
2. Instal library Pygame via terminal/command prompt:
   ```bash
   pip install pygame
