with open('logs/debug_voucher_v2_response.xml', 'r', encoding='utf-8') as f:
    content = f.read()

print(f"Total length: {len(content)} ({len(content)/1024/1024:.2f} MB)")
print(f"\nTag counts:")
print(f"  VOUCHER: {content.count('<VOUCHER>')}")
print(f"  TALLYMESSAGE: {content.count('<TALLYMESSAGE>')}")
print(f"  VOUCHERCOLLECTION: {content.count('VOUCHERCOLLECTION')}")

# Check structure
print(f"\nFirst 2000 chars:")
print(content[:2000])

# Try to find voucher pattern
import re
vouchers = re.findall(r'<VOUCHER>(.*?)</VOUCHER>', content[:50000], re.DOTALL)
print(f"\nVouchers in first 50KB: {len(vouchers)}")

# Check for TALLYMESSAGE structure
tallymsg = re.findall(r'<TALLYMESSAGE>(.*?)</TALLYMESSAGE>', content[:50000], re.DOTALL)
print(f"TALLYMESSAGE blocks in first 50KB: {len(tallymsg)}")

if tallymsg:
    print(f"\nFirst TALLYMESSAGE (first 500 chars):")
    print(tallymsg[0][:500])
