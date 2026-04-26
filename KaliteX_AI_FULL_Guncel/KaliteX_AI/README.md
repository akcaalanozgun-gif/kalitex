# KaliteX AI MVP v1

Yerel ağ/PC üzerinde çalışan Flask + SQLite tabanlı kalite kontrol uygulaması.

## Başlatma
Windows üzerinde `BASLAT.bat` dosyasına çift tıklayın. İlk çalıştırmada sanal ortam kurulur, bağımlılıklar yüklenir ve SQLite veritabanı otomatik oluşturulur.

## Varsayılan kullanıcılar
- Admin: `admin` / `admin123`
- Kontrol: `kontrol` / `kontrol123`

İlk kurulumdan sonra şifreleri admin panelinden değiştirme ekranı sonraki sürüme operasyonel gereksinim olarak bırakılmıştır.

## Operasyonel varsayımlar
- Uygulama yerel kullanım içindir; internet bağlantısı gerektirmez.
- AI öneri servisi MVP'de kural tabanlı öneri üretir; harici model entegrasyonu için arayüz hazırdır.
- Fotoğraflar `uploads/quality_photos` altında saklanır.
- Raporlar `exports/excel` ve `exports/pdf` altına oluşturulur.
