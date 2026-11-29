# Cleaning log

## WARN (11)
- [ingest] Ecosystem-Statistics-UPI-Upi-applications-2025-Apr.xlsx: internal title 'UPI Apps (Dec'24)' disagrees with filename; trusting filename (volume continuity checked in validation)
- [clean] 2024-01: 'Slice' appears 2x after normalizing (summed)
- [clean] 2024-07: 'Federal Bank Apps' appears 2x after normalizing (summed)
- [clean] 2025-08: 'Others' appears 2x after normalizing (summed)
- [validate] FY24-25 Q2: app-file quarter sum vs PDF -1.22% (43,897 vs 44,440 Mn)
- [validate] FY24-25 Q3: app-file quarter sum vs PDF -1.33% (48,149 vs 48,797 Mn)
- [validate] FY24-25 Q4: app-file quarter sum vs PDF -1.46% (50,651 vs 51,404 Mn)
- [validate] FY25-26 Q1: app-file quarter sum vs PDF -1.58% (54,098 vs 54,966 Mn)
- [validate] FY25-26 Q2: app-file quarter sum vs PDF -1.70% (58,107 vs 59,110 Mn)
- [validate] FY25-26 Q3: app-file quarter sum vs PDF -2.26% (61,383 vs 62,803 Mn)
- [validate] FY25-26 Q4: app-file quarter sum vs PDF -1.56% (63,726 vs 64,739 Mn)

## REVIEW (7)
- [clean] Possible duplicate apps NOT merged: 'AU Small Finance Bank Apps' vs 'ESAF Small Finance Bank Apps'
- [clean] Possible duplicate apps NOT merged: 'AU Small Finance Bank Apps' vs 'Unity Small Finance Bank Apps'
- [clean] Possible duplicate apps NOT merged: 'Citi Bank Apps' vs 'ICICI Bank Apps'
- [clean] Possible duplicate apps NOT merged: 'Equitas Small Finance Bank Apps' vs 'Unity Small Finance Bank Apps'
- [clean] Possible duplicate apps NOT merged: 'Equitas Small Finance Bank Apps' vs 'Utkarsh Small Finance Bank Apps'
- [clean] Possible duplicate apps NOT merged: 'Fino Payments Bank Apps' vs 'Jio Payments Bank Apps'
- [clean] Possible duplicate apps NOT merged: 'HDFC Bank Apps' vs 'IDFC Bank Apps'

## INFO (35)
- [ingest] Ecosystem-Statistics-UPI-Upi-applications-2024-Apr.xlsx.xls: non-standard extension, opened as xlsx by content
- [ingest] Ecosystem-Statistics-UPI-Upi-applications-2024-Mar.xlsx.xls: non-standard extension, opened as xlsx by content
- [ingest] 33 month files, 2730 app-month rows; numeric-cell-count per row: {10: 2556, 8: 173, 9: 1}
- [clean] App names: 224 raw spellings -> 143 canonical apps (rules: strip '#', collapse whitespace, case-insensitive, ignore punctuation/spaces)
- [clean] Merged spellings for 'PhonePe': ['PhonePe', 'Phonepe']
- [clean] Merged spellings for 'Paytm': ['Paytm', 'Paytm (OCL )', 'Paytm (OCL)', 'Paytm Payments Bank App']
- [clean] Merged spellings for 'Whatsapp': ['WhatsApp', 'Whatsapp']
- [clean] Merged spellings for 'Slice': ['SLICE', 'Slice', 'slice']
- [clean] Merged spellings for 'Omni Card': ['Omni Card', 'OmniCard', 'Omnicard']
- [clean] Merged spellings for 'AU Small Finance Bank Apps': ['AU Small Finance Bank Apps', 'Au Small Finance Bank Apps']
- [clean] Merged spellings for 'Gokiwi': ['Go Kiwi', 'Gokiwi']
- [clean] Merged spellings for 'Shri Ram One': ['Shri Ram One', 'Shriram One']
- [clean] Merged spellings for 'Fino Payments Bank Apps': ['Fino Payments Bank Apps', 'Fino Payments bank Apps']
- [clean] Merged spellings for 'Tata Neu': ['Tata Neu', 'TataNeu']
- [clean] Merged spellings for 'Dhani': ['DHANI', 'Dhani']
- [clean] Merged spellings for 'Punjab Sind Bank Apps': ['Punjab And Sind Bank Apps', 'Punjab Sind Bank Apps']
- [clean] Merged spellings for 'Cheq': ['CheQ', 'Cheq']
- [clean] Merged spellings for 'Fam Pay by Trio': ['Fam Pay by Trio', 'FamPay by Trio', 'Fampay by Trio']
- [clean] Merged spellings for 'Pop Club': ['POPClub', 'Pop Club']
- [clean] Merged spellings for 'Rapipay': ['Rapi Pay', 'Rapipay']
- [clean] Merged spellings for 'FamApp by Trio': ['Fam App by Trio', 'FamApp by Trio']
- [clean] Merged spellings for 'Kredit Pe': ['Kredit Pe', 'Kredit.Pe']
- [clean] Merged spellings for 'Obopay': ['OBOPAY', 'Obopay']
- [clean] Merged spellings for 'Jar': ['JAR', 'Jar']
- [clean] Merged spellings for 'jUMMP': ['Jummp', 'jUMMP']
- [ingest] Product stats: 7 months. Indian-format strings (e.g. '31,52,929.46') parsed by stripping commas; verified magnitudes against PDF (Bn x 100 = Cr).
- [validate] 2026-04: app-file total vs Product-stats volume gap -0.64%
- [validate] 2026-05: app-file total vs Product-stats volume gap -0.60%
- [validate] 2026-06: app-file total vs Product-stats volume gap -0.59%
- [validate] 2026-07: app-file total vs Product-stats volume gap -0.55%
- [validate] 2026-08: app-file total vs Product-stats volume gap -0.51%
- [validate] 2026-09: app-file total vs Product-stats volume gap -0.56%
- [validate] FY23-24 Q4: app-file quarter sum vs PDF +0.57% (37,961 vs 37,746 Mn)
- [validate] FY24-25 Q1: app-file quarter sum vs PDF -0.99% (40,817 vs 41,225 Mn)
- [validate] Month gaps in app data: none (2024-01 to 2026-09)

