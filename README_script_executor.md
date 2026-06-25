# 🚀 Compliance Script Executor

Bu script, `compliance_analysis_detailed.csv` dosyasını okuyarak OS türüne uygun compliance script'lerini çalıştırır.

## ✨ Özellikler

- **OS Otomatik Tespiti**: Windows, Linux, macOS otomatik tespit edilir
- **Güvenli Dry-Run Modu**: Varsayılan olarak script'ler gerçekten çalıştırılmaz, sadece test edilir
- **Compliance Filtreleme**: Belirli compliance türlerine göre filtrele
- **Detaylı Loglama**: Tüm çalıştırma sonuçları JSON formatında loglanır
- **Hata Yönetimi**: Timeout, hata durumları güvenli şekilde yönetilir

## 🖥️ Desteklenen OS'ler

- **Windows**: PowerShell script'leri çalıştırır
- **Linux**: Bash script'leri çalıştırır
- **macOS**: Bash script'leri çalıştırır (Linux uyumlu)

## 📋 Gereksinimler

```bash
pip3 install pandas
```

## 🎯 Kullanım

### Temel Kullanım (Dry-Run)

```bash
# Tüm uyumlu script'leri dry-run modunda test et
python3 compliance_script_executor.py

# Belirli CSV dosyası ile
python3 compliance_script_executor.py --csv compliance_analysis_detailed.csv
```

### Compliance Filtreleme

```bash
# Sadece PCI DSS script'lerini çalıştır
python3 compliance_script_executor.py --compliance pci_dss

# Birden fazla compliance türü
python3 compliance_script_executor.py --compliance pci_dss soc_2 iso_27001

# HIPAA compliance script'leri
python3 compliance_script_executor.py --compliance hipaa
```

### Script Sayısını Sınırlama

```bash
# İlk 5 script'i test et
python3 compliance_script_executor.py --max-scripts 5

# PCI DSS'den ilk 3 script
python3 compliance_script_executor.py --compliance pci_dss --max-scripts 3
```

### ⚠️ Live Execution (Gerçek Çalıştırma)

```bash
# DİKKAT: Bu mod script'leri gerçekten çalıştırır!
python3 compliance_script_executor.py --live --max-scripts 1

# Sadece 1 PCI DSS script'ini gerçekten çalıştır
python3 compliance_script_executor.py --compliance pci_dss --max-scripts 1 --live
```

## 📊 Çıktı Dosyaları

### Log Dosyası

Her çalıştırmada `script_execution_log_YYYYMMDD_HHMMSS.json` dosyası oluşturulur:

```json
{
  "execution_info": {
    "timestamp": "2025-08-19T11:38:23.523425",
    "os_type": "macOS",
    "csv_file": "compliance_analysis_detailed.csv",
    "total_scripts": 5
  },
  "results": [
    {
      "check_id": "37000",
      "title": "Ensure /tmp is a separate partition.",
      "script_language": "Bash",
      "status": "completed",
      "exit_code": 0,
      "stdout": "...",
      "stderr": "...",
      "execution_time": "2025-08-19T11:38:23.522759"
    }
  ]
}
```

## 🔍 Script Durumları

- **dry_run**: Dry-run modunda test edildi
- **completed**: Başarıyla çalıştırıldı
- **error**: Çalıştırma hatası
- **timeout**: 5 dakika timeout
- **skipped**: OS uyumsuzluğu nedeniyle atlandı

## 🛡️ Güvenlik

- **Varsayılan Dry-Run**: Script'ler varsayılan olarak gerçekten çalıştırılmaz
- **Timeout Koruması**: Her script maksimum 5 dakika çalışabilir
- **Geçici Dosyalar**: Script'ler geçici dizinde çalıştırılır ve temizlenir
- **Hata Yalıtımı**: Bir script'in hatası diğerlerini etkilemez

## 📋 Örnek Komutlar

```bash
# Hızlı test - İlk 3 script'i dry-run
python3 compliance_script_executor.py --max-scripts 3

# PCI DSS compliance kontrolü
python3 compliance_script_executor.py --compliance pci_dss --max-scripts 10

# SOC 2 kontrollerini gerçekten çalıştır (DİKKAT!)
python3 compliance_script_executor.py --compliance soc_2 --max-scripts 2 --live

# Tüm ISO 27001 kontrollerini dry-run
python3 compliance_script_executor.py --compliance iso_27001
```

## ⚠️ Önemli Notlar

1. **Live Execution Riski**: `--live` parametresi sistem ayarlarınızı değiştirebilir!
2. **Yedek Alın**: Live execution öncesi sistem yedeği alın
3. **Test Ortamı**: Önce test ortamında deneyin
4. **Log Takibi**: Çalıştırma loglarını mutlaka kontrol edin

## 🐛 Sorun Giderme

### CSV Dosyası Bulunamıyor

```bash
# Önce main.py ile CSV oluşturun
python3 main.py
```

### Pandas Hatası

```bash
pip3 install pandas
```

### Script Çalıştırma İzni (Linux/macOS)

Script otomatik olarak executable yapılır, manuel müdahale gerekmez.
