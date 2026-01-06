"""
POC: Analyze Tally Response Fields
Step 3: Parse XML response and extract all available fields
"""
import xml.etree.ElementTree as ET
import os
from collections import defaultdict

def analyze_response():
    """Analyze XML response and list all fields"""
    
    # Find latest response file
    files = [f for f in os.listdir('.') if f.startswith('response_raw_') and f.endswith('.xml')]
    
    if not files:
        print("❌ No response file found!")
        print("Run 1_send_request.py first")
        return
    
    latest_file = sorted(files)[-1]
    print("=" * 60)
    print("POC: Analyzing Tally Response Fields")
    print("=" * 60)
    print(f"\nAnalyzing file: {latest_file}")
    
    # Parse XML
    with open(latest_file, 'r', encoding='utf-8') as f:
        xml_content = f.read()
    
    root = ET.fromstring(xml_content)
    ledgers = root.findall('.//LEDGER')
    
    print(f"Found {len(ledgers)} ledger(s)")
    
    if not ledgers:
        print("❌ No ledgers found in response")
        return
    
    # Analyze all ledgers to find all possible fields
    all_fields = defaultdict(int)
    field_samples = {}
    
    print(f"\nAnalyzing all {len(ledgers)} ledgers...")
    
    for ledger in ledgers:
        # Get all elements recursively
        for elem in ledger.iter():
            field_name = elem.tag
            all_fields[field_name] += 1
            
            # Store sample value (non-empty)
            if elem.text and elem.text.strip() and field_name not in field_samples:
                field_samples[field_name] = elem.text.strip()
    
    # Sort by frequency
    sorted_fields = sorted(all_fields.items(), key=lambda x: x[1], reverse=True)
    
    print(f"\n✅ Found {len(sorted_fields)} unique field types")
    
    # Create detailed report
    report_file = "field_analysis_report.txt"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("TALLY LEDGER FIELDS ANALYSIS REPORT\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"Total Ledgers Analyzed: {len(ledgers)}\n")
        f.write(f"Unique Fields Found: {len(sorted_fields)}\n\n")
        
        f.write("=" * 80 + "\n")
        f.write("ALL AVAILABLE FIELDS (Sorted by Frequency)\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"{'#':<5} {'Field Name':<40} {'Count':<10} {'Sample Value'}\n")
        f.write("-" * 80 + "\n")
        
        for i, (field, count) in enumerate(sorted_fields, 1):
            sample = field_samples.get(field, "")
            if len(sample) > 30:
                sample = sample[:27] + "..."
            f.write(f"{i:<5} {field:<40} {count:<10} {sample}\n")
        
        # Categorize fields
        f.write("\n\n" + "=" * 80 + "\n")
        f.write("FIELD CATEGORIES\n")
        f.write("=" * 80 + "\n\n")
        
        categories = {
            "Basic Info": ["NAME", "GUID", "PARENT", "ALIAS"],
            "Contact": ["ADDRESS", "EMAIL", "MOBILE", "PHONE", "CONTACT"],
            "Tax": ["GST", "PAN", "TAN", "TAX", "GSTIN"],
            "Bank": ["BANK", "ACCOUNT", "IFSC", "SWIFT"],
            "Balance": ["OPENING", "CLOSING", "BALANCE"],
            "Mailing": ["MAILING", "STATE", "COUNTRY", "PINCODE", "CITY"],
            "Other": []
        }
        
        categorized = {cat: [] for cat in categories}
        
        for field, count in sorted_fields:
            field_upper = field.upper()
            categorized_flag = False
            
            for category, keywords in categories.items():
                if category == "Other":
                    continue
                for keyword in keywords:
                    if keyword in field_upper:
                        categorized[category].append((field, count))
                        categorized_flag = True
                        break
                if categorized_flag:
                    break
            
            if not categorized_flag:
                categorized["Other"].append((field, count))
        
        for category, fields in categorized.items():
            if fields:
                f.write(f"\n{category}:\n")
                f.write("-" * 40 + "\n")
                for field, count in fields:
                    sample = field_samples.get(field, "")
                    if len(sample) > 25:
                        sample = sample[:22] + "..."
                    f.write(f"  {field:<35} ({count:>3}) {sample}\n")
    
    print(f"\n✅ Detailed report saved: {report_file}")
    
    # Print summary to console
    print("\n" + "=" * 60)
    print("FIELD CATEGORIES SUMMARY")
    print("=" * 60)
    
    for category, fields in categorized.items():
        if fields:
            print(f"\n{category}: {len(fields)} fields")
            for field, count in fields[:5]:  # Show first 5
                print(f"  - {field}")
            if len(fields) > 5:
                print(f"  ... and {len(fields) - 5} more")
    
    print("\n" + "=" * 60)
    print(f"Full report: {report_file}")
    print("=" * 60)

if __name__ == "__main__":
    analyze_response()
