import subprocess
import sys

print("=" * 60)
print("Backend Status Check")
print("=" * 60)

# Check port 8001
result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True, timeout=5)
port_8001 = ':8001' in result.stdout

print(f"\nPort 8001 (Backend): {'RUNNING' if port_8001 else 'NOT RUNNING'}")

if not port_8001:
    print("\n[ERROR] Backend is NOT running!")
    print("\nPlease start backend:")
    print("  python run.py")
    print("\nOr check if there are any errors in the terminal.")
else:
    print("\n[OK] Backend is running normally.")
    print("Visit: http://localhost:8001/docs")

print("\n" + "=" * 60)
