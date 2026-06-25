# 📁 Output Klasör Yapısı

Main.py artık tüm çıktı dosyalarını organize edilmiş bir klasör yapısında oluşturuyor.

## 🗂️ Klasör Yapısı

```
outputs/
└── run_YYYYMMDD_HHMMSS/
    ├── sca_data/           # SCA ham verileri
    │   └── sca_checks.json
    ├── prompts/            # Gemini AI prompts
    │   └── generation_prompts.json
    ├── scripts/            # Üretilen script'ler
    │   └── final_scripts_output.json
    ├── compliance/         # Compliance analizi
    │   └── compliance_grouped_scripts.json
    ├── csv_exports/        # CSV formatında export'lar
    │   ├── compliance_analysis_detailed.csv
    │   ├── compliance_analysis_summary.csv
    │   ├── compliance_analysis_combinations.csv
    │   └── compliance_analysis_by_os.csv
    └── logs/              # Çalıştırma logları
        └── run_summary.json
```

## 📋 Dosya Açıklamaları

### 📊 SCA Data (`sca_data/`)
- **`sca_checks.json`**: Wazuh'dan alınan ve filtrelenmiş SCA kontrollerinin ham verisi

### 🤖 Prompts (`prompts/`)
- **`generation_prompts.json`**: Gemini AI'ya gönderilen prompt'ların listesi

### 📜 Scripts (`scripts/`)
- **`final_scripts_output.json`**: Üretilen tüm script'lerin detaylı bilgileri

### 🎯 Compliance (`compliance/`)
- **`compliance_grouped_scripts.json`**: Compliance türlerine göre gruplandırılmış script'ler

### 📈 CSV Exports (`csv_exports/`)
- **`*_detailed.csv`**: Tüm script'lerin detaylı bilgileri (22 sütun)
- **`*_summary.csv`**: Compliance gruplarının özeti
- **`*_combinations.csv`**: Compliance kombinasyonları analizi
- **`*_by_os.csv`**: OS türlerine göre dağılım

### 📝 Logs (`logs/`)
- **`run_summary.json`**: Çalıştırma özeti ve dosya konumları

## 🔄 Kullanım

### Main Script Çalıştırma
```bash
python3 main.py
```

Her çalıştırmada yeni bir `run_YYYYMMDD_HHMMSS` klasörü oluşturulur.

### Script Executor ile Kullanım
```bash
# Otomatik olarak en son CSV'yi bulur
python3 compliance_script_executor.py

# Belirli CSV dosyası ile
python3 compliance_script_executor.py --csv outputs/run_20250819_143022/csv_exports/compliance_analysis_detailed.csv
```

## 🎯 Avantajlar

### 🗂️ **Organize Yapı**
- Her çalıştırma ayrı klasörde
- Dosya türlerine göre gruplandırma
- Kolay navigasyon

### ⏰ **Zaman Damgası**
- Her run benzersiz timestamp ile
- Tarihsel takip mümkün
- Karşılaştırma yapılabilir

### 🔍 **Kolay Bulma**
- Script executor otomatik CSV bulur
- Dosya konumları run_summary.json'da
- Tutarlı isimlendirme

### 📊 **Analiz Kolaylığı**
- CSV'ler Excel'de açılabilir
- JSON'lar programatik analiz için
- Log dosyaları debugging için

## 📋 Run Summary Örneği

```json
{
  "run_info": {
    "timestamp": "2025-08-19 14:30:22",
    "output_directory": "outputs/run_20250819_143022",
    "total_checks": 609,
    "cached_count": 450,
    "new_count": 159
  },
  "compliance_summary": {
    "pci_dss_count": 45,
    "gdpr_count": 12,
    "iso_27001_count": 78,
    "soc_2_count": 34,
    "hipaa_count": 23,
    "all_five_compliance_count": 0,
    "multiple_compliance_count": 417,
    "no_compliance_count": 0
  },
  "file_locations": {
    "sca_checks": "outputs/run_20250819_143022/sca_data/sca_checks.json",
    "generation_prompts": "outputs/run_20250819_143022/prompts/generation_prompts.json",
    "final_scripts": "outputs/run_20250819_143022/scripts/final_scripts_output.json",
    "compliance_groups": "outputs/run_20250819_143022/compliance/compliance_grouped_scripts.json",
    "csv_files": {
      "detailed": "outputs/run_20250819_143022/csv_exports/compliance_analysis_detailed.csv",
      "summary": "outputs/run_20250819_143022/csv_exports/compliance_analysis_summary.csv",
      "combinations": "outputs/run_20250819_143022/csv_exports/compliance_analysis_combinations.csv",
      "by_os": "outputs/run_20250819_143022/csv_exports/compliance_analysis_by_os.csv"
    }
  }
}
```

## 🧹 Temizlik

Eski run'ları silmek için:

```bash
# 7 günden eski run'ları sil
find outputs -name "run_*" -type d -mtime +7 -exec rm -rf {} +

# Belirli run'ı sil
rm -rf outputs/run_20250819_143022
```

## 🔧 Özelleştirme

Klasör yapısını değiştirmek için `main.py`'daki `create_output_directories()` fonksiyonunu düzenleyin.
