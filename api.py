from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List

# import Core Engine and Rules
from core.engine import LinterEngine
from rules.cpp_rules import CppRules
from rules.python_rules import PythonRules

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Smart Linter API")

# Cấu hình CORS để cho phép Frontend gọi API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Bạn có thể thay đổi thành ["http://localhost:3000"] ở môi trường production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Khởi tạo các bộ rules và Engine để tái sử dụng
rules_factory = {
    "python": PythonRules(),
    "cpp": CppRules()
}
engine = LinterEngine(indent_step= 4)

# 1. Định nghĩa dữ liệu Frontend gửi lên (Request)
class CodeSubmitRequest(BaseModel):
    code: str
    language: str #Python hoặc Cpp Hoặc JS ..v.v

# 2. Định nghĩa dữ liệu Backend trả về cho 1 dòng code (Response Item)
class LineResult(BaseModel):
    line_number: int
    content: str
    actual_indent: int
    expected_indent: int
    status: str #'OK' hoặc 'ERROR'
    error_message: Optional[str] = None

# Định nghĩa tổng thể dữ liệu trả về
class LinterResponse(BaseModel):
    total_lines: int
    total_errors: int
    results: List[LineResult]

@app.post("/api/v1/lint", response_model=LinterResponse)
async def lint_code(request: CodeSubmitRequest):
    # 1. Kiểm tra ngôn ngữ có được hỗ trợ không
    language = request.language.lower()
    if language not in rules_factory:
        raise HTTPException(status_code = 400, detail=f"Ngôn ngữ {language} chưa được hỗ trợ")
    parser = rules_factory[language]

    # 2. Tiền xử lý: Tách code thành dòng
    lines = request.code.splitlines()

    # Danh sách lưu trữ mapping giữa index của lines và index của features đưa vào engine
    # Vì những dòng trống/comment sẽ bị loại ra khỏi engine

    valid_features = []
    valid_line_indices = []

    for i, line in enumerate(lines):
        f = parser.get_line_features(line)
        if f is not None:
            valid_features.append(f)
            valid_line_indices.append(i)

    # 3. Chạy qua "Bộ não" NumPy
    errors, expected = engine.analyze(valid_features)

    # 4. Đóng gói kết quả trả về cho Frontend
    results = []
    error_count = 0

    # Lặp qua các dòng hợp lệ đã được xử lý
    for idx, list_idx in enumerate(valid_line_indices):
        line_content = lines[list_idx]
        actual = valid_features[idx][0]
        exp = int(expected[idx])
        err_val = errors[idx]

        if err_val == 0:
            status = "OK"
            msg = None
        else:
            status = "ERROR"
            error_count += 1
            if err_val > 0:
                msg = f"Dư {int(err_val)} khoảng trắng."
            else:
                msg = f"Thiếu {abs(int(err_val))} khoảng trắng."

        results.append(LineResult(
            line_number=list_idx + 1,
            content = line_content,
            actual_indent = actual,
            expected_indent = exp,
            status = status,
            error_message = msg
        ))

    return LinterResponse(
        total_lines = len(lines),
        total_errors = sum(1 for e in errors if e != 0),
        results=results
    )