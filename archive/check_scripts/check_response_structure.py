with open('logs/debug_voucher_response.xml', 'r', encoding='utf-8') as f:
    content = f.read()

print(f"Total length: {len(content)}")
print(f"VOUCHER tags: {content.count('<VOUCHER>')}")
print(f"VOUCHERCOLLECTION: {content.count('VOUCHERCOLLECTION')}")

# Find structure
import re
vouchers = re.findall(r'<VOUCHER>(.*?)</VOUCHER>', content, re.DOTALL)
print(f"\nVouchers found by regex: {len(vouchers)}")

if vouchers:
    print(f"First voucher length: {len(vouchers[0])} chars")
    print(f"\nFirst 500 chars of first voucher:")
    print(vouchers[0][:500])
