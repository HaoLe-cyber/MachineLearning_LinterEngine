from rules.cpp_rules import CppRules
from core.engine import LinterEngine

user_code = """
    int main() {
    int a = 10;
    if (a > 5) {
        print("Lỗi thụt lề ở đây");
    }
return 0;
}"""

parser = CppRules()
engine = LinterEngine(indent_step=4)

lines = user_code.split('\n')
features = [parser.get_line_features(l) for l in lines if parser.get_line_features(l) is not None]

errors, expected = engine.analyze(features)

print(f"{'Code':<30} | {'Thực tế':<8} | {'Kỳ vọng':<8} | {'Kết luận'}")
print("-" * 65)
clean_lines = [l for l in lines if l.strip() and not l.strip().startswith('//')]

for i, line in enumerate(clean_lines):
    status = "OK" if errors[i] == 0 else f"Dư {int(errors[i])}" if errors[i] > 0 else f"Thiếu {abs(int(errors[i]))}"
    print(f"{line:<30} | {int(features[i][0]):<8} | {int(expected[i]):<8} | {status}")