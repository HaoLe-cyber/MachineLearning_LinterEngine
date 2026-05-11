import numpy as np


class LinterEngine:
    def __init__(self, indent_step=4):
        self.indent_step = indent_step

    def analyze(self, features_list):
        """
        Phân tích lỗi thụt lề cho cả ngôn ngữ dùng Ngoặc (C++) và dùng Lề (Python).
        features_list: List các vector [indent, is_block_start, is_block_end, keyword_type]
        """
        X = np.array(features_list)
        n_lines = X.shape[0]
        if n_lines == 0:
            return np.array([]), np.array([])

        # Tách các cột đặc trưng
        actual_indents = X[:, 0]
        block_starts = X[:, 1]
        block_ends = X[:, 2]

        # Khởi tạo mảng kết quả
        expected_indents = np.zeros(n_lines)

        # Mốc lề bắt đầu (thường là 0)
        current_expected = actual_indents[0]
        expected_indents[0] = current_expected

        if block_starts[0] == 1:
            current_expected += self.indent_step

        # Quét tuyến tính O(n) qua mảng NumPy để xử lý Trạng thái dây chuyền
        for i in range(1, n_lines):
            # 1. XỬ LÝ GIẢM LỀ TƯỜNG MINH (Cho C++, Java...)
            # Dấu } xuất hiện -> giảm ngay 1 level
            if block_ends[i] == 1:
                current_expected = max(0, current_expected - self.indent_step)

            # 2. XỬ LÝ GIẢM LỀ NGẦM ĐỊNH (Cho Python, YAML...)
            # Nếu lề thực tế nhỏ hơn kỳ vọng VÀ là một mốc lề hợp lệ (chia hết cho indent_step)
            elif actual_indents[i] < current_expected and actual_indents[i] % self.indent_step == 0:
                # Chấp nhận sự thụt lùi này làm mốc kỳ vọng mới
                if block_starts[i-1] == 0:
                    current_expected = actual_indents[i]

            # Gán lề kỳ vọng cho dòng hiện tại
            expected_indents[i] = current_expected

            # 3. XỬ LÝ TĂNG LỀ CHO DÒNG TIẾP THEO (Dùng chung cho mọi ngôn ngữ)
            # Dấu { hoặc : xuất hiện ở dòng này -> dòng sau phải tăng lề
            if block_starts[i] == 1:
                current_expected += self.indent_step

        # Tính toán ma trận sai lệch bằng NumPy Vectorization
        errors = actual_indents - expected_indents

        return errors, expected_indents