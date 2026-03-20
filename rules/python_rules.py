import re
import sys

class PythonRules:
    def __init__(self):
        # 1. Regex kiểm tra thụt đầu dòng (lấy ra các khoảng trắng)
        self.indent_re = re.compile(r'^(\s*)')

        # 2. Regex kiểm tra dòng bắt đầu bằng 1 block và kết thúc bằng ":"
        self.block_start_re = re.compile(r':\s*(#.*)?$')

        # 3. Regex phân loại từ khóa (keywords)
        # nhóm 1: Định nghĩa (def, class)
        self.definition_re = re.compile(r'^\s*(def|class)\s+')
        # nhóm 2: Cấu trúc điều khiển (if, else, for, while, try, except, with)
        self.control_re = re.compile(r'^\s*(if|else|for|while|try|except)\s+')

    def get_line_features(self, line):
        if not line.strip() or line.strip().startswith('#'):
            return None

        # f1 Số lượng khoảng trắng
        indent_match = self.indent_re.match(line)
        f1_indent = len(indent_match.group(1)) if indent_match else 0

        # f2 Có phải dòng bắt đầu với Block không? (0 or 1)
        f2_is_block_start = 1 if self.block_start_re.search(line) else 0

        # f3 Có phải là đóng khối không? (không: 0 or có: 1)
        f3_is_block_end = 0
        # f4: phân loại từ khóa (0: không có, 1: def|class, 2: if/for/while...)
        f4_keyword_type = 0
        if self.definition_re.search(line):
            f4_keyword_type = 1
        elif self.control_re.search(line):
            f4_keyword_type = 2

        return [f1_indent, f2_is_block_start, f3_is_block_end, f4_keyword_type]

# rules = PythonRules()
# line = input("Code: ")
# result = rules.get_line_features(line)
#
# print(result)
