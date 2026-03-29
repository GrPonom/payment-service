from fastapi import HTTPException, status

HTTP_401_UNAUTHORIZED = HTTPException(
    detail='Unauthorized',
    status_code=status.HTTP_401_UNAUTHORIZED,
)
HTTP_404_NOT_FOUND = HTTPException(
    detail='Not Found',
    status_code=status.HTTP_404_NOT_FOUND,
)
HTTP_422_UNPROCESSABLE_CONTENT = HTTPException(
    detail='Unprocessable Content',
    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
)
