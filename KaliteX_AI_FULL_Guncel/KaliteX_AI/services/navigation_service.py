from services.permission_service import can_access

MODULES = [
    {'key': 'dashboard', 'label': 'Dashboard', 'purpose': 'Günlük operasyon özeti ve hızlı komutlar', 'endpoint': 'dashboard', 'icon': '⌂'},
    {'key': 'quality_new', 'label': 'Yeni Kalite Kontrol', 'purpose': 'Yeni kontrol kaydı açma', 'endpoint': 'quality_form', 'icon': '+'},
    {'key': 'quality_records', 'label': 'Devam Eden Kontroller', 'purpose': 'Son kalite kayıtlarını izleme', 'endpoint': 'dashboard', 'icon': '✓'},
    {'key': 'nonconformity', 'label': 'Uygunsuzluklar', 'purpose': 'Hata/risk kaydı ve aksiyon açma', 'endpoint': 'nonconformity', 'icon': '!'},
    {'key': 'actions', 'label': 'Aksiyon Takibi', 'purpose': 'Sorumlu departman faaliyet takibi', 'endpoint': 'nonconformity', 'icon': '↻'},
    {'key': 'history', 'label': 'Proje / Seri No Geçmişi', 'purpose': 'Proje ve seri numarası geçmişi', 'endpoint': 'dashboard', 'icon': '#'},
    {'key': 'photo_archive', 'label': 'Fotoğraflı Hata Arşivi', 'purpose': 'Kanıt fotoğrafları ve hata görselleri', 'endpoint': 'nonconformity', 'icon': '▧'},
    {'key': 'reports', 'label': 'Raporlar', 'purpose': 'Excel ve PDF kalite çıktıları', 'endpoint': 'dashboard', 'icon': '▤'},
    {'key': 'ai_center', 'label': 'AI Analiz Merkezi', 'purpose': 'Uygunsuzluk önerileri ve kalite içgörüleri', 'endpoint': 'dashboard', 'icon': 'AI'},
    {'key': 'admin', 'label': 'Admin Paneli', 'purpose': 'Kullanıcı ve sistem yönetimi', 'endpoint': 'admin', 'icon': '⚙'},
]

DASHBOARD_COMMANDS = [
    {'key': 'quality_new', 'label': 'Yeni Kontrol', 'description': 'Kalite kontrol formunu aç', 'endpoint': 'quality_form', 'class': 'kx-btn-command'},
    {'key': 'nonconformity', 'label': 'Uygunsuzluk Aç', 'description': 'Hata kaydı, risk ve aksiyon başlat', 'endpoint': 'nonconformity', 'class': 'kx-btn-ai'},
    {'key': 'reports', 'label': 'Rapor Al', 'description': 'Kalite kayıtlarından çıktı üret', 'endpoint': 'dashboard', 'class': 'kx-btn-command'},
    {'key': 'ai_center', 'label': 'AI Önerileri', 'description': 'Açık önerileri gözden geçir', 'endpoint': 'dashboard', 'class': 'kx-btn-ai'},
]


def visible_modules(role):
    return [m for m in MODULES if can_access(role, m['key'])]


def dashboard_commands(role):
    return [c for c in DASHBOARD_COMMANDS if can_access(role, c['key'])]
