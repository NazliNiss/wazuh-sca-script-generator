#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import pandas as pd
from main import ComplianceGrouper

def test_detailed_csv():
    """
    Sadece detailed CSV'yi test eder ve üretir
    """
    
    # Final scripts output'u yükle
    try:
        with open("yedek/final_scripts_output.json", "r", encoding="utf-8") as f:
            final_output = json.load(f)
        print(f"✅ {len(final_output)} script yüklendi")
    except FileNotFoundError:
        print("❌ final_scripts_output.json dosyası bulunamadı!")
        print("Önce 'python3 main.py' çalıştırarak dosyayı oluşturun.")
        return
    except Exception as e:
        print(f"❌ Dosya yüklenirken hata: {e}")
        return
    
    # Sadece detailed CSV oluştur
    print("\n📊 Detailed CSV oluşturuluyor...")
    grouper = ComplianceGrouper()
    
    try:
        # Sadece ana CSV'yi oluştur
        main_data = []
        for script in final_output:
            compliance_types = grouper.extract_compliance_types(script)
            
            # Generated script'i temizle (markdown kod bloklarını kaldır)
            generated_script = script.get('generated_script', '')
            if generated_script.startswith('```'):
                lines = generated_script.split('\n')
                if lines[0].startswith('```'):
                    lines = lines[1:]
                if lines and lines[-1].strip() == '```':
                    lines = lines[:-1]
                generated_script = '\n'.join(lines)
            
            row = {
                'check_id': script.get('check_id', ''),
                'title': script.get('title', ''),
                'os_type': script.get('os_type', ''),
                'script_language': script.get('script_language', ''),
                'compliance_count': len(compliance_types),
                'compliance_types': ', '.join(sorted(compliance_types)) if compliance_types else 'None',
                'has_pci_dss': 'pci_dss' in compliance_types,
                'has_gdpr': 'gdpr' in compliance_types,
                'has_iso_27001': 'iso_27001' in compliance_types,
                'has_soc_2': 'soc_2' in compliance_types,
                'has_hipaa': 'hipaa' in compliance_types,
                'has_all_five': set(compliance_types) == grouper.wanted_compliances,
                'from_cache': script.get('from_cache', False),
                'has_error': 'error' in script,
                'error_message': script.get('error', ''),
                'generated_script': generated_script,
                'script_length': len(generated_script) if generated_script else 0
            }
            
            # SCA check detayları
            sca_check = script.get('sca_check', {})
            row.update({
                'description': sca_check.get('description', ''),
                'rationale': sca_check.get('rationale', ''),
                'remediation': sca_check.get('remediation', ''),
                'condition': sca_check.get('condition', ''),
                'rules_count': len(sca_check.get('rules', []))
            })
            
            main_data.append(row)
        
        # CSV'yi kaydet
        df = pd.DataFrame(main_data)
        csv_filename = "yedek/compliance_analysis_detailed.csv"
        df.to_csv(csv_filename, index=False, encoding='utf-8')
        
        print(f"✅ Detailed CSV oluşturuldu: {csv_filename}")
        print(f"📊 {len(df)} satır, {len(df.columns)} sütun")
        
        # Sütun listesi
        print(f"\n📋 CSV Sütunları:")
        for i, col in enumerate(df.columns.tolist(), 1):
            print(f"  {i:2d}. {col}")
        
        # İlk script'in özet bilgisi
        if len(df) > 0:
            first_row = df.iloc[0]
            print(f"\n📝 İlk script örneği:")
            print(f"  Check ID: {first_row['check_id']}")
            print(f"  Title: {first_row['title'][:60]}...")
            print(f"  OS: {first_row['os_type']}")
            print(f"  Compliance: {first_row['compliance_types']}")
            print(f"  Script uzunluğu: {first_row['script_length']} karakter")
            print(f"  Cache'den: {first_row['from_cache']}")
        
        print(f"\n🎯 Test tamamlandı! {csv_filename} dosyası hazır.")
        
    except Exception as e:
        print(f"❌ CSV oluşturulurken hata: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_detailed_csv()