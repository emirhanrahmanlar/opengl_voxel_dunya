# OpenGL Voxel Dünya Simülasyonu

## Kısa Proje Açıklaması
Bu proje, Bilgisayar Grafikleri dersi final projesi kapsamında geliştirilmiş, OpenGL tabanlı etkileşimli bir 3B voxel dünya simülasyonudur. Projede prosedürel arazi üretimi, dinamik gece/gündüz ışıklandırması, zıplama mekaniği, çarpışma (fizik) kontrolleri ve 2B kullanıcı arayüzü (HUD) bulunmaktadır.

## Kullanılan Kütüphaneler
Uygulama geliştirilirken aşağıdaki kütüphanelerden yararlanılmıştır:
* **PyOpenGL (OpenGL & OpenGL.GLU):** 3B sahne oluşturma, matris dönüşümleri ve donanım hızlandırmalı render işlemleri için.
* **glfw:** Pencere oluşturma, kamera kontrolü ve klavye/mouse girdilerini yakalamak için.
* **math & random:** Sinüs ve kosinüs dalgalarıyla prosedürel arazi oluşturmak için.
* **Pygame:** Doku (Texture) görsellerini sisteme yüklemek ve şeffaflık (alpha blending) ayarları için.

## Kurulum ve Çalıştırma Adımları
Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları izleyebilirsiniz:

1. Python 3.1 sürümünün sisteminizde kurulu olduğundan emin olun.
2. Gerekli bağımlılıkları indirmek için terminal veya komut satırına şu komutu girin:
   `pip install PyOpenGL glfw`
3. Proje klasörüne giderek ana Python dosyasını çalıştırın:
   `python VoxelDunya.py`

## Kontrol Tuşları
Sistemdeki etkileşimli kontroller şu şekildedir:
* **W, A, S, D:** İleri, Sola, Geriye, Sağa hareket.
* **Fare (Mouse):** Kamera bakış açısını değiştirme.
* **Boşluk (Space):** Zıplama.
* **ESC:** Simülasyondan çıkış.