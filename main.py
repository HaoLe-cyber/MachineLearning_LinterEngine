from pyexpat import features

from rules.python_rules import PythonRules
from core.engine import LinterEngine

user_code = """def hello():
print("Lỗi ở đây nè")
    return True
"""

# 1. Khởi tạo các bộ phận
parser = PythonRules()
engine = LinterEngine(indent_step= 4)

# 2. Trích xuất đặc trưng
lines = user_code.split("\n")
features = []
for line in lines:
    f = parser.get_line_features(line)
    if f: features.append(f)

# 3. Chạy LinterEngine
errors, expected = engine.analyze(features)

# 4. Xuất kết quả
print(f"{'Line Content':<30} | {'Actual':<7} | {'Expected':<8} | {'Status'}")
print("-" * 65)

for i, line in enumerate([l for l in lines if l.strip()]):
    status = "OK" if errors[i] == 0 else f"ERR ({errors[i]})"
    print(f"{line:<30} | {features[i][0]:<7} | {int(expected[i]):<8} | {status}")