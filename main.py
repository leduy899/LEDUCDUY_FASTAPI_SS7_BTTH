from fastapi import FastAPI, status, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

promo_codes_db = {
    "SUMMER25": {"code": "SUMMER25", "discount_rate": 0.15, "max_budget": 50000000, "is_active": True},
    "WELCOME50": {"code": "WELCOME50", "discount_rate": 0.50, "max_budget": 10000000, "is_active": False}
}

class PromoInternal(BaseModel):
    code: str
    discount_rate: float
    max_budget: int
    is_active: bool

class PromoPublic(BaseModel):
    """Model này chỉ chứa các trường an toàn, tự động lọc bỏ max_budget và is_active."""
    code: str
    discount_rate: float


@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    """Ép kiểu định dạng JSON cố định (envelope) cho mọi lỗi HTTPException."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "data": None,
            "error": "Bad Request" if exc.status_code == 400 else "Not Found", # Tùy chỉnh tên lỗi theo status code
            "message": exc.detail,
            "timestamp": datetime.now().isoformat(),
            "path": request.url.path
        }
    )


@app.get("/promos/{code}", response_model=PromoPublic, status_code=status.HTTP_200_OK)
async def get_promo(code: str):
    """
    Tra cứu mã giảm giá.
    Sử dụng response_model=PromoPublic để Pydantic tự động cắt bỏ dữ liệu nhạy cảm.
    """
    promo = promo_codes_db.get(code)
    
    if not promo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mã giảm giá không tồn tại"
        )
        
    if not promo["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã giảm giá đã hết hạn sử dụng"
        )
        
    return promo
