ROLE_LABELS = {
    'admin': 'Admin',
    'inspector': 'Kalite Kontrol',
    'production': 'Üretim',
    'viewer': 'Görüntüleme',
}

ROLE_PERMISSIONS = {
    'admin': {'dashboard', 'quality_new', 'quality_records', 'nonconformity', 'actions', 'history', 'photo_archive', 'reports', 'ai_center', 'admin'},
    'inspector': {'dashboard', 'quality_new', 'quality_records', 'nonconformity', 'actions', 'history', 'photo_archive', 'reports', 'ai_center'},
    'production': {'dashboard', 'actions', 'history', 'photo_archive'},
    'viewer': {'dashboard', 'history', 'photo_archive', 'reports'},
}


def normalize_role(role):
    return (role or 'viewer').strip().lower()


def role_label(role):
    return ROLE_LABELS.get(normalize_role(role), role or 'Görüntüleme')


def can_access(role, permission):
    return permission in ROLE_PERMISSIONS.get(normalize_role(role), set())
