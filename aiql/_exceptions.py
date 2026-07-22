class AiqlError(Exception):
    def __init__(self, status_code: int, detail: object, message: str | None = None):
        if message is None:
            if isinstance(detail, str):
                message = detail
            else:
                message = f"AiQL API request failed with status {status_code}"
        super().__init__(message)
        self.status_code = status_code
        self.detail = detail
