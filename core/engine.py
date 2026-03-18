import numpy as np

class LinterEngine:
    def __init__(self, indent_step = 4):
        self.indent_step = indent_step

    def analyze(self, features_list):
        """
        Dùng NumPy để phân tích lỗi thụt lề.
        features_list: List các vector [indent, is_block_start, keyword_type]
        """
        # 1. Chuyển list thành NumPy Array (Ma trận đặc trưng)
        X = np.array(features_list)

        n_lines = X.shape[0] # n_lines = 3
        if n_lines < 2:
            return []

        # 2. Lấy cột Indent thực tế (cột 0) và cột Block Start (cột 1)
        actual_indent = X[:, 0]
        block_starts = X[:, 1]

        # 3. Calc Expected Indent
        expected_indent = np.zeros(n_lines)

        expected_indent[0] = actual_indent[0]

        for i in range(1, n_lines):
            if block_starts[i - 1] == 1:
                expected_indent[i] = expected_indent[i-1] + self.indent_step
            else:
                expected_indent[i] = actual_indent[i]

        # Delta = Thực tế - kỳ vọng
        error = actual_indent - expected_indent

        return error, expected_indent