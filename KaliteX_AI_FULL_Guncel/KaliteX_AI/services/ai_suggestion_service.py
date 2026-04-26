def suggest_for_nonconformity(error_type, description, risk_level):
    text = f"{error_type} {description}".lower()
    actions = []
    if any(k in text for k in ['titreşim', 'balans', 'vibrasyon']):
        actions.append('Balans kontrolü, rulman yataklama doğrulaması ve titreşim ölçüm raporu istenmeli.')
    if any(k in text for k in ['kaynak', 'çatlak', 'deformasyon']):
        actions.append('Kaynak dikişi görsel kontrolü ve gerekiyorsa NDT kontrol planı açılmalı.')
    if any(k in text for k in ['boya', 'kaplama', 'pas']):
        actions.append('Yüzey hazırlık, boya kalınlığı ve kuruma şartları tekrar doğrulanmalı.')
    if any(k in text for k in ['elektrik', 'motor', 'kablo']):
        actions.append('Elektrik bağlantı şeması, izolasyon ve motor etiket değerleri kontrol edilmeli.')
    if not actions:
        actions.append('Kök neden, düzeltici faaliyet ve sorumlu termin bilgisi kalite ekibi tarafından netleştirilmeli.')
    if risk_level in ['Yüksek', 'Kritik']:
        actions.append('Sevkiyat blokajı değerlendirilmelidir.')
    return ' '.join(actions)


def suggest_for_quality_record(items):
    not_ok = [i for i in items if i.get('status') == 'NOT_OK']
    if not not_ok:
        return 'Kontrol sonucu uygun görünüyor. Final onay öncesi fotoğraf ve seri numarası eşleşmesini doğrulayın.'
    titles = ', '.join(i.get('title', '') for i in not_ok)
    return f'Uygun olmayan maddeler: {titles}. Açıklama, fotoğraf kanıtı ve sorumlu bölüm ataması tamamlanmadan kayıt kapatılmamalıdır.'


def build_quality_suggestion(*args, **kwargs):
    """Backward compatible alias for older app versions that import build_quality_suggestion."""
    if args and isinstance(args[0], list):
        return suggest_for_quality_record(args[0])
    return suggest_for_quality_record([])
